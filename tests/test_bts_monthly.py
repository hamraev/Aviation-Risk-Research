"""Synthetic offline monthly gate checks; no network or student data."""
import csv
import json

import pytest

from scripts.validation.bts_monthly import (
    MONTHLY_FIELDS, compare_months, month_dates, require_receipt, validate_file,
)


def sample(tmp_path, month='2023-01', *, headers=None, **changes):
    path = tmp_path / 'raw' / f'{month}.csv'
    path.parent.mkdir(exist_ok=True)
    fields = headers or MONTHLY_FIELDS + ['']
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for i, day in enumerate(sorted(month_dates(month))):
            row = dict(FlightDate=day, Reporting_Airline='AA', DOT_ID_Reporting_Airline='1',
                       IATA_CODE_Reporting_Airline='AA', Origin='ORD', OriginAirportID='100',
                       OriginAirportSeqID='10001', Dest='DFW', DestAirportID='101',
                       DestAirportSeqID='10101', Cancelled='1' if i == 0 else '0',
                       Diverted='0', ArrTime='' if i == 0 else '2400')
            row.update(changes)
            writer.writerow(row)
    return path


def test_receipt_required_versioned_and_unchanged(tmp_path):
    path = sample(tmp_path)
    root = tmp_path / 'checks'
    with pytest.raises(ValueError, match='validate --months'):
        require_receipt(path, '2023-01', root=root)
    assert not root.exists()
    report = validate_file(path, '2023-01', root=root)
    assert not report['reused']
    assert report['status'] == 'quality_checked'
    assert report['header_aliases'][-1] == f'__unnamed_{len(MONTHLY_FIELDS)+1}'
    assert report['column_names'][-1] == ''
    nulls = {r['Cancelled']: r['missing_counts'] for r in report['nulls_by_status']}
    assert nulls['1']['ArrTime'] == 1
    assert nulls['0']['ArrTime'] == 0
    reused = validate_file(path, '2023-01', root=root)
    assert reused['reused'] and reused['report_path'] == report['report_path']
    assert require_receipt(path, '2023-01', root=root) == reused
    with pytest.raises(ValueError):
        require_receipt(path, '2023-02', root=root)
    path.write_bytes(path.read_bytes().replace(b'DFW', b'DEN'))
    with pytest.raises(ValueError):
        require_receipt(path, '2023-01', root=root)
    changed = validate_file(path, '2023-01', root=root)
    assert changed['report_path'] != report['report_path']
    assert len(list(root.rglob('report.json'))) == 2


def test_cross_month_evidence_and_alignment(tmp_path):
    first = sample(tmp_path)
    second = sample(tmp_path, '2023-02', headers=MONTHLY_FIELDS[::-1] + [''],
                    OriginAirportID='102', DOT_ID_Reporting_Airline='2', DepDelay='-1.5')
    results = [validate_file(path, path.stem, root=tmp_path / 'checks')
               for path in [first, second]]
    comparison = compare_months(results)
    json.dumps(comparison)
    assert comparison['compatible']
    assert comparison['record_count'] == 59
    assert comparison['schema_changes'][0]['ordered_headers_changed']
    assert 'DepDelay' in comparison['schema_changes'][0]['inferred_type_changes']
    assert {'reporting', 'iata', 'airport'} <= {
        c['domain'] for c in comparison['identifier_conflicts']}
    third = sample(tmp_path, '2023-03', headers=MONTHLY_FIELDS + ['', 'Extra'])
    results.append(validate_file(third, third.stem, root=tmp_path / 'checks'))
    assert not compare_months(results)['compatible']


def test_same_month_airport_roles_and_missing_identifiers(tmp_path):
    path = sample(tmp_path, Dest='ORD')
    report = validate_file(path, path.stem, root=tmp_path / 'checks')
    assert any(c['domain'] == 'airport' for c in report['identifier_conflicts'])
    incomplete = sample(tmp_path, '2023-02', headers=MONTHLY_FIELDS[:-1])
    bad = validate_file(incomplete, incomplete.stem, root=tmp_path / 'checks')
    assert bad['status'] == 'issues_found'
    assert bad['missing_required_fields'] == ['DestAirportSeqID']
    assert not compare_months([report, bad])['compatible']
    with pytest.raises(ValueError):
        require_receipt(incomplete, incomplete.stem, root=tmp_path / 'checks')
