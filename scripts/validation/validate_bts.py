"""Read-only, disk-backed BTS CSV profiling. No cleaning, deduplication or modeling."""
from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import json
import re
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

import duckdb

REQUIRED_FIELDS = (
    'FlightDate Reporting_Airline Flight_Number_Reporting_Airline Tail_Number Origin '
    'Dest CRSDepTime DepTime DepDelay CRSArrTime ArrTime ArrDelay Cancelled '
    'CancellationCode Diverted CarrierDelay WeatherDelay NASDelay SecurityDelay '
    'LateAircraftDelay Distance'
).split()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def month_dates(month: str) -> set[str]:
    if not re.fullmatch(r'\d{4}-\d{2}', month):
        raise ValueError('Expected month must have format YYYY-MM')
    year, number = map(int, month.split('-'))
    return {date(year, number, day).isoformat()
            for day in range(1, calendar.monthrange(year, number)[1] + 1)}


def inspect_records(path: Path, delimiter: str = ',') -> dict:
    """Independent streaming shape check; do not repair malformed records."""
    result = {'complete': True, 'records_seen': 0, 'wrong_width_records': 0,
              'blank_records': 0, 'examples': [], 'syntax_error': None}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True, delimiter=delimiter)
        try:
            header = next(reader)
        except StopIteration:
            raise ValueError('CSV has no header') from None
        if not header:
            raise ValueError('CSV header is blank')
        result['original_column_names'] = header
        try:
            for row in reader:
                result['records_seen'] += 1
                if not row:
                    result['blank_records'] += 1
                if len(row) != len(header):
                    result['wrong_width_records'] += 1
                    if len(result['examples']) < 10:
                        result['examples'].append({'ending_physical_line': reader.line_num,
                                                   'field_count': len(row)})
        except (csv.Error, UnicodeError) as exc:
            result['complete'] = False
            result['syntax_error'] = {'ending_physical_line': reader.line_num,
                                      'message': str(exc)}
    return result


def profile(path: Path, expected_month: str, output: Path,
            memory_limit: str = '512MB', *, extra_checks=None) -> dict:
    """Write a JSON report and any rejected lines; never write to the source.

    Aggregates cover parser-accepted records only. Any malformed records are
    counted, retained in rejects.jsonl and cause a failing validation status.
    Exact duplicates mean equal parsed strings across ALL columns, including
    unnamed columns; no type casts, trimming or NA-token normalization is used.
    """
    expected = month_dates(expected_month)
    path = path.resolve(strict=True)
    output = output.resolve()
    if output == path or path.parent == output or path.parent in output.parents:
        raise ValueError('Output must be outside the raw source directory')
    # Fail rather than overwrite an earlier technical report.
    output.mkdir(parents=True, exist_ok=False)
    report = {'file_path': str(path), 'file_size_bytes': path.stat().st_size,
              'sha256': sha256(path), 'expected_month': expected_month,
              'validation_date': datetime.now(timezone.utc).isoformat(),
              'python_version': sys.version.split()[0], 'duckdb_version': duckdb.__version__,
              'status': 'blocked', 'scope': 'technical validation only', 'errors': []}
    try:
        _profile(path, output, report, expected, memory_limit, extra_checks)
    except Exception as exc:
        report['status'] = 'blocked'
        report['errors'].append(f'{type(exc).__name__}: {exc}')
    report['source_unchanged'] = (path.stat().st_size == report['file_size_bytes']
                                  and sha256(path) == report['sha256'])
    if not report['source_unchanged']:
        report['status'] = 'blocked'
        report['errors'].append('Source changed during validation; rerun against a stable snapshot.')
    (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    return report


def _profile(path: Path, output: Path, report: dict, expected: set[str], memory: str,
             extra_checks=None) -> None:
    audit = inspect_records(path)
    report['csv_audit'] = audit
    if not audit['complete']:
        raise ValueError('CSV syntax/encoding audit incomplete; no rows silently discarded')
    headers = audit['original_column_names']
    report['column_count'] = len(headers)
    report['column_names'] = headers
    report['unnamed_column_positions'] = [i + 1 for i, h in enumerate(headers) if not h]
    report['duplicate_column_names'] = sorted({h for h in headers if headers.count(h) > 1})
    report['required_fields'] = {h: headers.count(h) == 1 for h in REQUIRED_FIELDS}
    report['missing_required_fields'] = [h for h, ok in report['required_fields'].items() if not ok]
    names = [f'c{i:03}' for i in range(len(headers))]
    columns = dict.fromkeys(names, 'VARCHAR')
    lookup = {h: names[i] for i, h in enumerate(headers) if h and headers.count(h) == 1}
    with tempfile.TemporaryDirectory(prefix='bts-', dir=output) as scratch:
        con = duckdb.connect(str(Path(scratch) / 'profile.duckdb'))
        try:
            con.execute('SET memory_limit = ?', [memory])
            con.execute('SET threads = 2')
            con.execute('SET preserve_insertion_order = false')
            con.execute('SET temp_directory = ?', [str(Path(scratch) / 'spill')])
            con.execute('''CREATE TABLE raw AS SELECT * FROM read_csv(
                ?, columns=?, auto_detect=false, header=true, delim=',', quote='"',
                escape='"', nullstr='', force_not_null=?, allow_quoted_nulls=false,
                strict_mode=true, null_padding=false, parallel=false,
                store_rejects=true, rejects_limit=0)''', [str(path), columns, names])
            count = con.execute('SELECT count(*) FROM raw').fetchone()[0]
            report['record_count'] = count
            error_count, rejected_rows = con.execute(
                'SELECT count(*), count(DISTINCT line) FROM reject_errors').fetchone()
            report['malformed_records'] = {'duckdb_rejected_rows': rejected_rows,
                                           'parser_error_count': error_count,
                                           'wrong_width_records': audit['wrong_width_records'],
                                           'blank_records': audit['blank_records']}
            report['record_count_reconciled'] = (
                count + rejected_rows + audit['blank_records'] == audit['records_seen'])
            report['metrics_scope'] = 'parser-accepted records; inspect rejects before any downstream use'
            cursor = con.execute('SELECT * FROM reject_errors')
            keys = [item[0] for item in cursor.description]
            with (output / 'rejects.jsonl').open('w') as stream:
                while batch := cursor.fetchmany(1000):
                    for row in batch:
                        stream.write(json.dumps(dict(zip(keys, row)), default=str) + '\n')
            expressions = []
            for name in names:
                value = f"NULLIF({name}, '')"
                expressions.extend([
                    f"count(*) FILTER (WHERE {value} IS NULL)",
                    f"count(*) FILTER (WHERE {value} IS NOT NULL AND try_cast({value} AS BIGINT) IS NULL)",
                    f"count(*) FILTER (WHERE {value} IS NOT NULL AND try_cast({value} AS DOUBLE) IS NULL)",
                    f"count(*) FILTER (WHERE {value} IS NOT NULL AND try_cast({value} AS DATE) IS NULL)",
                ])
            stats = con.execute('SELECT ' + ','.join(expressions) + ' FROM raw').fetchone()
            report['columns'] = []
            for i, header in enumerate(headers):
                missing, not_int, not_double, not_date = stats[i * 4:i * 4 + 4]
                # DOUBLE first: BIGINT casting can round fractional values.
                value = f"NULLIF({names[i]}, '')"
                dtype = 'VARCHAR'
                if missing == count:
                    dtype = 'UNKNOWN_ALL_MISSING'
                elif not_double == 0:
                    fractional = con.execute(f'''SELECT count(*) FROM raw WHERE
                        try_cast({value} AS DOUBLE) != trunc(try_cast({value} AS DOUBLE))
                        OR NOT isfinite(try_cast({value} AS DOUBLE))''').fetchone()[0]
                    dtype = 'BIGINT' if not_int == 0 and fractional == 0 else 'DOUBLE'
                elif not_date == 0:
                    dtype = 'DATE'
                report['columns'].append({'original_column_name': header, 'position': i + 1,
                    'inferred_data_type': dtype, 'storage_type': 'VARCHAR',
                    'missing_count': missing,
                    'missing_percentage': round(100 * missing / count, 6) if count else None,
                    'missing_value_representation': 'empty parsed field (quoted or unquoted); no other tokens normalized'})
            unique_count = con.execute('SELECT count(*) FROM (SELECT DISTINCT * FROM raw)').fetchone()[0]
            report['exact_duplicate_row_count'] = count - unique_count
            report['duplicate_definition'] = 'extra rows with equal parsed field strings in every column; not byte-level quote equality'
            report['distinct_counts'] = {field: con.execute(
                f"SELECT count(DISTINCT NULLIF({lookup[field]}, '')) FROM raw").fetchone()[0]
                if field in lookup else None for field in ['Reporting_Airline', 'Origin', 'Dest']}
            report['date_coverage'] = None
            if 'FlightDate' in lookup:
                field = lookup['FlightDate']
                dates = {row[0].isoformat() for row in con.execute(
                    f"SELECT DISTINCT try_cast(NULLIF({field}, '') AS DATE) FROM raw").fetchall() if row[0]}
                invalid = con.execute(f"SELECT count(*) FROM raw WHERE {field} != '' AND try_cast({field} AS DATE) IS NULL").fetchone()[0]
                report['date_coverage'] = {'minimum': min(dates) if dates else None,
                    'maximum': max(dates) if dates else None, 'distinct_reporting_dates': len(dates),
                    'missing_dates': sorted(expected - dates), 'out_of_month_dates': sorted(dates - expected),
                    'invalid_date_values': invalid}
            report['unexpected_field_values'] = {}
            for field in ['Cancelled', 'Diverted', 'DepDel15', 'ArrDel15', 'DivReachedDest']:
                if field in lookup:
                    col = lookup[field]
                    report['unexpected_field_values'][field] = _violations(con, col,
                        f"try_cast({col} AS DOUBLE) IS NULL OR try_cast({col} AS DOUBLE) NOT IN (0,1)")
            for field in ['CRSDepTime', 'DepTime', 'CRSArrTime', 'ArrTime']:
                if field in lookup:
                    col = lookup[field]
                    report['unexpected_field_values'][field] = _violations(con, col,
                        f"NOT regexp_full_match({col}, '[0-9]{{1,4}}') OR try_cast({col} AS INTEGER) > 2400 OR (try_cast({col} AS INTEGER) % 100) >= 60")
            for field in ['DepDelay', 'ArrDelay', 'Distance', 'CarrierDelay', 'WeatherDelay',
                          'NASDelay', 'SecurityDelay', 'LateAircraftDelay']:
                if field in lookup:
                    col = lookup[field]
                    condition = f"try_cast({col} AS DOUBLE) IS NULL OR NOT isfinite(try_cast({col} AS DOUBLE))"
                    if field not in ['DepDelay', 'ArrDelay']:
                        condition += f' OR try_cast({col} AS DOUBLE) < 0'
                    report['unexpected_field_values'][field] = _violations(con, col, condition)
            report['structural_missingness'] = {}
            if 'Diverted' in lookup:
                for field in ['ArrDelay', 'ActualElapsedTime']:
                    if field in lookup:
                        col, diverted = lookup[field], lookup['Diverted']
                        counts = con.execute(f'''SELECT
                            count(*) FILTER (WHERE try_cast({diverted} AS DOUBLE)=1 AND {col}=''),
                            count(*) FILTER (WHERE {col}='' AND (try_cast({diverted} AS DOUBLE) IS DISTINCT FROM 1)),
                            count(*) FILTER (WHERE try_cast({diverted} AS DOUBLE)=1 AND {col}!='')
                            FROM raw''').fetchone()
                        report['structural_missingness'][field] = dict(zip(
                            ['documented_diverted_nulls', 'other_missing_requires_review', 'nonmissing_despite_documented_diverted_null'], counts))
            report['missingness_note'] = ('Only ArrDelay and ActualElapsedTime nulls for diverted flights are established '
                'by the supplied BTS readme. Other missingness is unclassified, not automatically erroneous. '
                'CancellationCode domain and conditional delay-cause reporting rules require an additional codebook.')
            report['heuristic_rules_note'] = ('Binary indicators, numeric finiteness/nonnegativity and local HHMM syntax '
                '(including 2400) are technical checks, not complete official business-rule validation.')
            coverage = report['date_coverage']
            failed = (not count or report['missing_required_fields'] or rejected_rows
                      or audit['wrong_width_records'] or not report['record_count_reconciled']
                      or report['duplicate_column_names'] or report['exact_duplicate_row_count']
                      or any(v['count'] for v in report['unexpected_field_values'].values())
                      or (coverage and (coverage['missing_dates'] or coverage['out_of_month_dates'] or coverage['invalid_date_values'])))
            report['status'] = 'issues_found' if failed else 'quality_checked'
            if extra_checks is not None:
                extra_checks(con, lookup, names, report)
        finally:
            con.close()


def _violations(con, column: str, condition: str) -> dict:
    where = f"{column} != '' AND ({condition})"
    count = con.execute(f'SELECT count(*) FROM raw WHERE {where}').fetchone()[0]
    examples = con.execute(f'SELECT DISTINCT {column} FROM raw WHERE {where} LIMIT 10').fetchall()
    return {'count': count, 'examples': [row[0] for row in examples]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--expected-month', required=True, help='YYYY-MM')
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--memory-limit', default='512MB')
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error('Python 3.11 or newer is required')
    output = args.output_dir or Path('logs/validation') / (
        args.expected_month + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    try:
        report = profile(args.file, args.expected_month, output, args.memory_limit)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'{exc}\n')
    print(json.dumps({key: report.get(key) for key in
        ['status', 'record_count', 'column_count', 'sha256', 'date_coverage', 'errors']}, indent=2))
    print(f'Report: {output / "report.json"}')
    return {'quality_checked': 0, 'issues_found': 1, 'blocked': 2}[report['status']]


if __name__ == '__main__':
    raise SystemExit(main())
