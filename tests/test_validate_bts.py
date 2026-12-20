import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.validation.validate_bts import REQUIRED_FIELDS, month_dates, profile


def fixture_csv(tmp_path, rows, headers=None):
    path = tmp_path / 'raw' / 'flights.csv'
    path.parent.mkdir()
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers or REQUIRED_FIELDS)
        writer.writerows(rows)
    return path


def flight(day='2023-01-01', **changes):
    row = dict.fromkeys(REQUIRED_FIELDS, '')
    row.update(FlightDate=day, Reporting_Airline='AA', Origin='ORD', Dest='DFW',
               Cancelled='0.00', Diverted='0.00', CRSDepTime='0800', DepTime='0755',
               CRSArrTime='1000', ArrTime='1005', DepDelay='-5.00', ArrDelay='5.00',
               Distance='800.00', Flight_Number_Reporting_Airline='001')
    row.update(changes)
    return [row[key] for key in REQUIRED_FIELDS]


def test_complete_month_missingness_and_source_preservation(tmp_path):
    rows = [flight(f'2023-01-{i:02}') for i in range(1, 32)]
    path = fixture_csv(tmp_path, rows)
    before = path.read_bytes()
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['errors'] == []
    assert result['status'] == 'quality_checked'
    assert result['record_count'] == 31
    assert result['date_coverage']['missing_dates'] == []
    assert result['column_count'] == len(REQUIRED_FIELDS)
    assert result['distinct_counts'] == {'Reporting_Airline': 1, 'Origin': 1, 'Dest': 1}
    assert result['source_unchanged']
    assert path.read_bytes() == before
    assert result['sha256'] == hashlib.sha256(before).hexdigest()
    cols = {item['original_column_name']: item for item in result['columns']}
    assert cols['Tail_Number']['missing_count'] == 31
    assert cols['Tail_Number']['missing_percentage'] == 100
    assert cols['FlightDate']['inferred_data_type'] == 'DATE'
    assert cols['DepDelay']['inferred_data_type'] == 'BIGINT'


def test_duplicates_are_string_exact_not_numeric_equal(tmp_path):
    path = fixture_csv(tmp_path, [flight(), flight(), flight(Flight_Number_Reporting_Airline='1')])
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['errors'] == []
    assert result['status'] == 'issues_found'
    assert result['exact_duplicate_row_count'] == 1
    assert len(result['date_coverage']['missing_dates']) == 30


def test_malformed_width_is_reported_and_retained(tmp_path):
    path = fixture_csv(tmp_path, [flight(), ['too', 'short']])
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['errors'] == []
    assert result['status'] == 'issues_found'
    assert result['record_count'] == 1
    assert result['malformed_records']['duckdb_rejected_rows'] == 1
    assert result['csv_audit']['wrong_width_records'] == 1
    assert result['record_count_reconciled']
    assert 'too,short' in (tmp_path / 'output' / 'rejects.jsonl').read_text()


def test_diversion_nulls_and_invalid_values(tmp_path):
    headers = REQUIRED_FIELDS + ['ActualElapsedTime', '']
    path = fixture_csv(tmp_path, [flight(Diverted='1', ArrDelay='', Cancelled='2',
          DepTime='2460', Distance='-1', FlightDate='2024-07-01') + ['', '']], headers)
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['errors'] == []
    assert result['unexpected_field_values']['Cancelled']['count'] == 1
    assert result['unexpected_field_values']['DepTime']['count'] == 1
    assert result['unexpected_field_values']['Distance']['count'] == 1
    assert result['structural_missingness']['ArrDelay']['documented_diverted_nulls'] == 1
    assert result['structural_missingness']['ActualElapsedTime']['documented_diverted_nulls'] == 1
    assert result['date_coverage']['out_of_month_dates'] == ['2024-07-01']
    assert result['unnamed_column_positions'] == [len(headers)]


def test_invalid_date_and_missing_required_field(tmp_path):
    path = fixture_csv(tmp_path, [['not-a-date']], ['FlightDate'])
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['date_coverage']['invalid_date_values'] == 1
    assert 'Cancelled' in result['missing_required_fields']
    assert result['distinct_counts']['Origin'] is None


def test_fractional_values_not_inferred_as_integer(tmp_path):
    path = fixture_csv(tmp_path, [flight(DepDelay='1.5')])
    result = profile(path, '2023-01', tmp_path / 'output')
    cols = {item['original_column_name']: item for item in result['columns']}
    assert cols['DepDelay']['inferred_data_type'] == 'DOUBLE'


def test_unclosed_quote_is_blocked_not_clean(tmp_path):
    path = fixture_csv(tmp_path, [])
    with path.open('a') as stream:
        stream.write('"unterminated\n')
    result = profile(path, '2023-01', tmp_path / 'output')
    assert result['status'] == 'blocked'
    assert not result['csv_audit']['complete']
    assert result['source_unchanged']


def test_never_overwrites_report_or_source(tmp_path):
    path = fixture_csv(tmp_path, [flight()])
    with pytest.raises(ValueError):
        profile(path, '2023-01', path.parent / 'output')
    profile(path, '2023-01', tmp_path / 'output')
    with pytest.raises(FileExistsError):
        profile(path, '2023-01', tmp_path / 'output')


def test_leap_month_and_invalid_month():
    assert len(month_dates('2024-02')) == 29
    for month in ['2023-13', '2023-1', '2023-01-01']:
        with pytest.raises(ValueError):
            month_dates(month)


def test_cli_failure_exit_and_json_report(tmp_path):
    path = fixture_csv(tmp_path, [flight()])
    run = subprocess.run([sys.executable, '-m', 'scripts.validation.validate_bts', str(path),
        '--expected-month', '2023-01', '--output-dir', str(tmp_path / 'output')], capture_output=True)
    assert run.returncode == 1
    assert json.loads((tmp_path / 'output' / 'report.json').read_text())['record_count'] == 1
