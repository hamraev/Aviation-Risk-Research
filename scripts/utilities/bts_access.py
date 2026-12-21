"""Offline access to checksum-bound, technically validated BTS monthly records."""
import argparse
from contextlib import contextmanager
from datetime import date
import json
import os
from pathlib import Path
import shutil
import tempfile
from uuid import uuid4

import duckdb
from duckdb import ColumnExpression as col, ConstantExpression as val

from scripts.download.bts_months import resolve_month
from scripts.validation.bts_monthly import compare_months, require_receipt, validate_file
from scripts.validation.validate_bts import sha256

CACHE = Path('data/interim/bts')
EXPORT = Path('data/processed')
LOG = Path('logs/bts_access')
VERSION = 1
AIRLINES = ('Reporting_Airline', 'DOT_ID_Reporting_Airline', 'IATA_CODE_Reporting_Airline')


def _directory(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f'Symlink in output path: {path}')
    path.mkdir(parents=True, exist_ok=True)
    return path


def _reports(months, july_path, validate=False):
    if not months or len(set(months)) != len(months):
        raise ValueError('Select one or more distinct months')
    check = validate_file if validate else require_receipt
    reports = []
    for month in months:
        path = resolve_month(month, july_path=july_path if month == '2024-07' else None)
        report = check(path, month)
        if report['status'] != 'quality_checked':
            raise ValueError(f"Review {month}: {report.get('report_path')}")
        reports.append(report)
    return reports


def _log(kind, data):
    target = _directory(LOG) / f'{kind}-{uuid4().hex}.json'
    with target.open('x') as stream:
        json.dump(data, stream, indent=2, default=str)
    return target


@contextmanager
def _database():
    with tempfile.TemporaryDirectory(dir=_directory(LOG)) as folder:
        with duckdb.connect(str(Path(folder) / 'access.duckdb')) as db:
            db.execute("SET memory_limit='512MB'")
            db.execute('SET threads=1')
            db.execute('SET enable_progress_bar=false')
            db.execute('SET preserve_insertion_order=true')
            yield db


def _raw(db, report):
    names = report['header_aliases']
    # Match the profiler: parsed text, including empty strings and leading zeros.
    # Bind constants once. Passing params directly to db.sql materializes the
    # entire relation in DuckDB 1.5, even for a small filtered projection.
    token = 'raw_' + uuid4().hex
    for key, value in [('path', str(report['file_path'])), ('names', names),
                       ('types', dict.fromkeys(names, 'VARCHAR'))]:
        db.execute(f'SET VARIABLE {token}_{key} = ?', [value])
    return db.sql(f"""SELECT * FROM read_csv(getvariable('{token}_path'),
        columns=getvariable('{token}_types'), auto_detect=false,
        header=true, delim=',', quote='"', escape='"', nullstr='',
        force_not_null=getvariable('{token}_names'), allow_quoted_nulls=false,
        strict_mode=true, null_padding=false, parallel=false)""")


def _cache_info(report):
    target = CACHE / (report['expected_month'] + '.parquet')
    return target, target.with_suffix('.json'), {
        'version': VERSION, 'source_sha256': report['sha256'],
        'original': report['column_names'], 'aliases': report['header_aliases'],
        'rows': report['record_count']}


def _cached(report):
    target, meta, expected = _cache_info(report)
    if any(p.is_symlink() for p in (target, meta, *target.parents)):
        return None
    if target.is_file() and meta.is_file():
        try:
            if json.loads(meta.read_text()) == dict(expected, parquet_sha256=sha256(target)):
                return target
        except (ValueError, OSError):
            pass
    return None


def _equivalent(db, report, target):
    # Ordered equality is stronger than a multiset check. Compare every parsed
    # cell (including nulls and repeated rows) in bounded, equal-size batches.
    from itertools import zip_longest
    left, right = db.cursor(), db.cursor()
    try:
        source = _raw(left, report).to_arrow_reader(8192)
        copy = right.read_parquet(str(target)).to_arrow_reader(8192)
        count = 0
        for a, b in zip_longest(source, copy):
            if a is None or b is None or not a.equals(b):
                raise ValueError('Parquet differs from source')
            count += a.num_rows
        if count != report['record_count']:
            raise ValueError('Parquet row count mismatch')
    finally:
        left.close()
        right.close()


def convert_parquet(report):
    """Create one immutable cache and its checksum receipt, or reuse both."""
    _directory(CACHE)
    target, meta, evidence = _cache_info(report)
    if _cached(report):
        return target
    if target.exists() or meta.exists():
        raise FileExistsError(f'Stale or incomplete cache; refusing overwrite: {target}')
    if shutil.disk_usage(CACHE).free < report['file_size_bytes'] + 512 * 1024**2:
        raise OSError('Insufficient free space for Parquet conversion and scratch')
    with _database() as db, tempfile.TemporaryDirectory(dir=CACHE) as folder:
        temp = Path(folder) / 'part.parquet'
        _raw(db, report).write_parquet(str(temp), row_group_size=16384)
        _equivalent(db, report, temp)
        if sha256(Path(report['file_path'])) != report['sha256']:
            raise ValueError('CSV changed during conversion')
        receipt = Path(folder) / 'receipt.json'
        receipt.write_text(json.dumps(dict(evidence, parquet_sha256=sha256(temp)), indent=2))
        os.link(temp, target)
        os.link(receipt, meta)
    return target


@contextmanager
def load_months(months, *, july_path=None, use_cache=True):
    """Yield a Flights wrapper. Consume its lazy relation inside the with block."""
    reports = _reports(months, july_path)
    comparison = compare_months(reports)
    if not comparison['compatible']:
        raise ValueError(f'Incompatible headers: {comparison["schema_changes"]}')
    with _database() as db:
        for i, report in enumerate(reports):
            cache = _cached(report) if use_cache else None
            rel = db.read_parquet(str(cache)) if cache else _raw(db, report)
            rel.create_view(f'month_{i}')
        combined = db.sql(' UNION ALL BY NAME '.join(
            f'SELECT * FROM month_{i}' for i in range(len(reports))))
        yield Flights(combined, {r['expected_month']: r['sha256'] for r in reports}, {})


class Flights:
    """Lazy relation with export provenance."""
    def __init__(self, relation, sources, filters):
        self.relation, self.sources, self.filters = relation, sources, filters

    def where(self, predicate, description):
        return Flights(self.relation.filter(predicate), self.sources,
                       {**self.filters, len(self.filters): description})


def filter_dates(data, start=None, end=None):
    start = date.fromisoformat(start) if start else date.min
    end = date.fromisoformat(end) if end else date.max
    if start > end:
        raise ValueError('Reversed interval')
    day = col('FlightDate').cast('DATE')
    return data.where((day >= val(start)) & (day <= val(end)), [str(start), str(end)])


def filter_airlines(data, values, field='Reporting_Airline'):
    if field not in AIRLINES or not values:
        raise ValueError('Specify a supported airline identifier and values')
    return data.where(col(field).isin(*map(val, values)), {field: values})


def filter_airports(data, values, role='either'):
    if role not in ('origin', 'destination', 'either') or not values:
        raise ValueError('Invalid airport filter')
    origin = col('Origin').isin(*map(val, values))
    dest = col('Dest').isin(*map(val, values))
    return data.where({'origin': origin, 'destination': dest, 'either': origin | dest}[role],
                      {role: values})


def inspect_schema(data):
    return dict(zip(data.relation.columns, map(str, data.relation.types)))


def inspect_missing(data):
    names = data.relation.columns
    expressions = ["""count(*) FILTER (WHERE NULLIF("{}", '') IS NULL)""".format(
        name.replace('"', '""')) for name in names]
    return dict(zip(names, data.relation.aggregate(','.join(expressions)).fetchone()))


def export_subset(data, output):
    target = Path(output)
    if (target.is_absolute() or '..' in target.parts or not target.is_relative_to(EXPORT)
            or target.suffix not in ('.csv', '.parquet')):
        raise ValueError('Use a relative CSV or Parquet path under data/processed/')
    _directory(target.parent)
    if os.path.lexists(target):
        raise FileExistsError(target)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder) / ('subset' + target.suffix)
        if target.suffix == '.csv':
            data.relation.write_csv(str(temp), header=True)
        else:
            data.relation.write_parquet(str(temp), row_group_size=16384)
        count = data.relation.aggregate('count(*)').fetchone()[0]
        os.link(temp, target)
    _log('export', dict(sources=data.sources, filters=data.filters, output=str(target),
                        rows=count, checksum=sha256(target)))
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ('validate', 'inspect', 'parquet', 'export'):
        cmd = sub.add_parser(action)
        cmd.add_argument('--months', nargs='+', required=True)
        cmd.add_argument('--july-path', type=Path)
        if action in ('inspect', 'export'):
            cmd.add_argument('--start')
            cmd.add_argument('--end')
            cmd.add_argument('--airline', action='append')
            cmd.add_argument('--airline-field', choices=AIRLINES, default=AIRLINES[0])
            cmd.add_argument('--airport', action='append')
            cmd.add_argument('--role', choices=['origin', 'destination', 'either'], default='either')
            cmd.add_argument('--csv-only', action='store_true')
        if action == 'inspect':
            cmd.add_argument('--schema', action='store_true')
            cmd.add_argument('--missing', action='store_true')
        if action == 'export':
            cmd.add_argument('--output', required=True)
    args = parser.parse_args()
    try:
        if args.action in ('validate', 'parquet'):
            reports = _reports(args.months, args.july_path, args.action == 'validate')
            if args.action == 'parquet':
                for report in reports:
                    print(convert_parquet(report))
                return 0
            result = compare_months(reports)
            result['inputs'] = [{k: r.get(k) for k in ('expected_month', 'record_count',
                'date_coverage', 'sha256', 'report_path', 'reused')} for r in reports]
            print(_log('comparison', result))
            print(json.dumps(result, indent=2, default=str))
            return int(not result['compatible'])
        with load_months(args.months, july_path=args.july_path, use_cache=not args.csv_only) as data:
            if args.start or args.end:
                data = filter_dates(data, args.start, args.end)
            if args.airline:
                data = filter_airlines(data, args.airline, args.airline_field)
            if args.airport:
                data = filter_airports(data, args.airport, args.role)
            if args.action == 'export':
                print(export_subset(data, args.output))
            else:
                result = {'rows': data.relation.aggregate('count(*)').fetchone()[0]}
                if args.schema:
                    result['schema'] = inspect_schema(data)
                if args.missing:
                    result['missing'] = inspect_missing(data)
                print(json.dumps(result, indent=2))
    except (ValueError, OSError, duckdb.Error) as exc:
        parser.error(str(exc))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
