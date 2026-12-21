"""Monthly access gate: immutable profile receipts and cross-month diagnostics."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4

from scripts.validation.validate_bts import REQUIRED_FIELDS, month_dates, profile, sha256

VERSION = 1  # Increment when the profile or extra checks change.
MONTHLY_FIELDS = REQUIRED_FIELDS + [
    'DOT_ID_Reporting_Airline', 'IATA_CODE_Reporting_Airline',
    'OriginAirportID', 'OriginAirportSeqID', 'DestAirportID', 'DestAirportSeqID',
]
PAIRS = [
    ('reporting', 'Reporting_Airline', 'DOT_ID_Reporting_Airline'),
    ('iata', 'IATA_CODE_Reporting_Airline', 'DOT_ID_Reporting_Airline'),
    ('airport', 'Origin', 'OriginAirportID'),
    ('airport', 'Dest', 'DestAirportID'),
    ('airport_sequence', 'OriginAirportID', 'OriginAirportSeqID'),
    ('airport_sequence', 'DestAirportID', 'DestAirportSeqID'),
]


def _monthly_checks(con, lookup, names, report):
    """Use the original disk-backed profile table, not a second CSV parser."""
    report['check_version'] = VERSION
    headers = report['column_names']
    aliases = [h or f'__unnamed_{i}' for i, h in enumerate(headers, 1)]
    report['header_aliases'] = aliases
    report['required_fields'] = {h: h in lookup for h in MONTHLY_FIELDS}
    report['missing_required_fields'] = [h for h in MONTHLY_FIELDS if h not in lookup]
    if len(set(h.casefold() for h in aliases)) != len(headers):
        report['errors'].append('Headers collide after blank aliases or case folding')
    if report['errors'] or report['missing_required_fields']:
        report['status'] = 'issues_found'
        return
    if report['columns'][headers.index('FlightDate')]['missing_count']:
        report['errors'].append('Rows missing FlightDate cannot be assigned to a month')
        report['status'] = 'issues_found'

    report['identifier_pairs'] = []
    for domain, left, right in PAIRS:
        a, b = lookup[left], lookup[right]
        pairs = con.execute(f"""SELECT DISTINCT {a}, {b} FROM raw
            WHERE {a} != '' AND {b} != '' ORDER BY 1, 2""").fetchall()
        report['identifier_pairs'].extend([domain, left, x, y] for x, y in pairs)
    report['identifier_conflicts'] = _conflicts([report])

    counts = ', '.join(f"count(*) FILTER (WHERE {col}='')" for col in names)
    rows = con.execute(f"""SELECT {lookup['Cancelled']}, {lookup['Diverted']},
        count(*), {counts} FROM raw GROUP BY 1, 2 ORDER BY 1, 2""").fetchall()
    report['nulls_by_status'] = [
        {'Cancelled': cancelled, 'Diverted': diverted, 'record_count': n,
         'missing_counts': dict(zip(aliases, missing))}
        for cancelled, diverted, n, *missing in rows
    ]


def _conflicts(reports):
    # Pool airport roles but never conflate reporting and IATA code systems.
    mappings = defaultdict(lambda: defaultdict(set))
    for report in reports:
        for domain, field, x, y in report.get('identifier_pairs', []):
            source = f"{report['expected_month']}:{field}"
            mappings[domain, 'forward', x][y].add(source)
            mappings[domain, 'reverse', y][x].add(source)
    return [{'domain': domain, 'direction': direction, 'value': value,
             'observed': {k: sorted(v) for k, v in targets.items()}}
            for (domain, direction, value), targets in mappings.items() if len(targets) > 1]


def _find(path, month, root):
    month_dates(month)
    path = Path(path).resolve(strict=True)
    digest = sha256(path)
    folder = Path(root) / f'bts-monthly-v{VERSION}' / month / digest
    for receipt in sorted(folder.glob('*/report.json'), reverse=True):
        try:
            data = json.loads(receipt.read_text())
        except json.JSONDecodeError:  # never reuse a partial report
            continue
        if (data.get('status') == 'quality_checked' and data.get('source_unchanged')
                and data.get('expected_month') == month and data.get('sha256') == digest
                and data.get('check_version') == VERSION
                and data.get('file_size_bytes') == path.stat().st_size
                and data.get('header_aliases') and data.get('identifier_pairs') is not None
                and data.get('nulls_by_status')):
            return folder, dict(data, reused=True, report_path=str(receipt), file_path=str(path))
    return folder, None


def require_receipt(path, month, *, root=Path('logs/validation')):
    """Read only. Never profile, fetch or accept an unchecked source."""
    _, report = _find(path, month, root)
    if report is None:
        raise ValueError(f'No matching successful receipt; run python -m '
                         f'scripts.utilities.bts_access validate --months {month}')
    return report


def validate_file(path, month, *, root=Path('logs/validation')):
    folder, report = _find(path, month, root)
    if report is not None:
        return report
    run = folder / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid4().hex)
    report = profile(Path(path), month, run, extra_checks=_monthly_checks)
    if report['sha256'] != folder.name:
        raise ValueError('File changed between receipt lookup and profiling')
    return dict(report, reused=False, report_path=str(run / 'report.json'))


def compare_months(reports):
    """Report content-dependent type drift without converting raw VARCHAR values."""
    if not reports:
        raise ValueError('Select at least one month')
    baseline = reports[0].get('header_aliases', [])
    compatible = all(r.get('status') == 'quality_checked' and r.get('source_unchanged')
                     for r in reports)
    changes = []
    for report in reports[1:]:
        current = report.get('header_aliases', [])
        old = dict(zip(baseline, reports[0].get('columns', [])))
        new = dict(zip(current, report.get('columns', [])))
        types = {name: [old[name]['inferred_data_type'], new[name]['inferred_data_type']]
                 for name in sorted(old.keys() & new.keys())
                 if old[name]['inferred_data_type'] != new[name]['inferred_data_type']}
        if baseline != current or types:
            changes.append({'month': report['expected_month'],
                            'added': sorted(set(current) - set(baseline)),
                            'removed': sorted(set(baseline) - set(current)),
                            'ordered_headers_changed': baseline != current,
                            'inferred_type_changes': types})
        if set(baseline) != set(current):
            compatible = False
    return {'compatible': bool(compatible and baseline),
            'baseline_month': reports[0]['expected_month'], 'schema_changes': changes,
            'identifier_conflicts': _conflicts(reports),
            'record_count': sum(r.get('record_count', 0) for r in reports)}
