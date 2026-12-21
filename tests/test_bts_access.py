"""Default tests are synthetic. Set BTS_VERIFY_LOCAL=1 for read-only pilot checks."""
import csv
import json
import os
import tempfile
from pathlib import Path

import pytest

from scripts.utilities import bts_access as access
from scripts.validation.bts_monthly import MONTHLY_FIELDS, month_dates


@pytest.fixture
def sample(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / 'raw' / 'original.csv'
    path.parent.mkdir()
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=MONTHLY_FIELDS + [''])
        writer.writeheader()
        for day in sorted(month_dates('2023-01')):
            writer.writerow(dict(FlightDate=day, Origin='ORD', Dest='DFW',
                                 Reporting_Airline='AA', DOT_ID_Reporting_Airline='01',
                                 CRSDepTime='0042', Cancelled='0', Diverted='0'))
    monkeypatch.setattr(access, 'resolve_month', lambda *a, **kw: path)
    return access.validate_file(path, '2023-01')


def test_access(sample):
    with access.load_months(['2023-01']) as data:
        assert access.inspect_schema(data)['FlightDate'] == 'VARCHAR'
        assert access.inspect_missing(data)['Tail_Number'] == 31
        subset = access.filter_dates(data, '2023-01-02', '2023-01-03')
        subset = access.filter_airlines(subset, ['01'], 'DOT_ID_Reporting_Airline')
        subset = access.filter_airports(subset, ['DFW'], 'destination')
        assert subset.relation.project('CRSDepTime').fetchall() == [('0042',)] * 2
        assert not access.filter_airports(subset, ['DFW'], 'origin').relation.fetchall()
        assert not access.filter_airlines(data, ["AA' OR 1=1 --"]).relation.fetchall()
        with pytest.raises(ValueError):
            access.filter_dates(data, '2024-01-01', '2023-01-01')
        with pytest.raises(ValueError):
            access.filter_airlines(data, ['AA'], 'bad')
        for ext in ('csv', 'parquet'):
            target = Path('data/processed') / ('out.' + ext)
            assert access.export_subset(subset, target) == 2
            with pytest.raises(FileExistsError):
                access.export_subset(subset, target)
        assert json.loads(next(access.LOG.glob('export*.json')).read_text())['rows'] == 2
        Path('data/processed/link').symlink_to(Path.cwd())
        for path in ['data/processed/link/x.csv', 'data/processed/../x.csv', 'data/raw/x.csv']:
            with pytest.raises(ValueError):
                access.export_subset(data, path)


def test_cli(sample, monkeypatch, capsys):
    import sys
    for action in ['validate', 'inspect', 'parquet', 'export']:
        args = ['bts_access', action, '--months', '2023-01']
        if action == 'inspect':
            args.extend(['--airline', 'AA', '--airport', 'ORD', '--schema', '--missing'])
        if action == 'export':
            args.extend(['--output', 'data/processed/cli.csv'])
        monkeypatch.setattr(sys, 'argv', args)
        assert access.main() == 0
        output = capsys.readouterr().out
        if action == 'inspect':
            assert json.loads(output)['rows'] == 31
    assert Path('data/processed/cli.csv').is_file()


def test_cache(sample):
    cache = access.convert_parquet(sample)
    assert access.convert_parquet(sample) == cache
    with access.load_months(['2023-01']) as data:
        assert access.inspect_missing(data)['ArrTime'] == 31
    cache.write_bytes(b'synthetic corruption')
    assert access._cached(sample) is None
    with pytest.raises(FileExistsError):
        access.convert_parquet(sample)
    with access.load_months(['2023-01']) as data:
        assert len(data.relation.fetchall()) == 31


def test_template_blank():
    rows = Path('docs/incident_evidence_template.md').read_text().splitlines()
    assert len(rows) == 5 and rows[-1].count('|') == 11
    assert not rows[-1].replace('|', '').strip()


@pytest.mark.skipif(os.getenv('BTS_VERIFY_LOCAL') != '1', reason='optional local pilot')
def test_local_pilots(monkeypatch):
    with tempfile.TemporaryDirectory() as folder:
        # macOS exposes its system temporary directory through /var -> /private/var.
        verify_pilots(Path(folder).resolve(), monkeypatch)


def verify_pilots(tmp_path, monkeypatch):
    months = ['2023-01', '2024-07']
    monkeypatch.setattr(access, 'CACHE', tmp_path / 'cache')
    registry = Path('docs/source_registry.json')
    original = registry.read_bytes()
    reports = access._reports(months, None, validate=True)
    rerun = access._reports(months, None, validate=True)
    assert all(r['reused'] for r in rerun)
    assert [r['report_path'] for r in reports] == [r['report_path'] for r in rerun]
    assert [r['record_count'] for r in reports] == [538837, 634613]
    assert access.compare_months(reports)['compatible']
    for r in reports:
        assert r['date_coverage']['distinct_reporting_dates'] == 31
        assert not r['date_coverage']['missing_dates']
        assert sum(group['record_count'] for group in r['nulls_by_status']) == r['record_count']
        cache = access.convert_parquet(r)
        print(r['expected_month'], 'temporary Parquet bytes', cache.stat().st_size)
        assert access._cached(r) == cache
    for cached in (False, True):
        with access.load_months(months, use_cache=cached) as data:
            assert data.relation.aggregate('count(*)').fetchone()[0] == 1173450
            assert len(access.inspect_schema(data)) == 110
            missing = access.inspect_missing(data)
            for name in missing:
                assert missing[name] == sum(
                    r['columns'][r['header_aliases'].index(name)]['missing_count'] for r in reports)
            first = data.relation.project('FlightDate, Reporting_Airline, Origin').limit(1).fetchone()
            filtered = access.filter_dates(data, first[0], first[0])
            filtered = access.filter_airlines(filtered, [first[1]])
            filtered = access.filter_airports(filtered, [first[2]], 'origin')
            assert filtered.relation.project('FlightDate, Reporting_Airline, Origin').distinct().fetchall() == [first]
    assert original == registry.read_bytes()
    for r in reports:
        assert access.sha256(Path(r['file_path'])) == r['sha256']
