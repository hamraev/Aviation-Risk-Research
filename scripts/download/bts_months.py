"""Offline BTS inventory by default; only explicitly enabled months can be fetched."""
import argparse
import fcntl
import json
import os
import re
import shutil
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from scripts.download.bts_table import reuse_extraction
from scripts.download.http_download import download, extract_zip, file_sha256
from scripts.utilities.acquisition_registry import ensure_month, record_asset, record_attempt

CANDIDATES = ('2022-11', '2022-12', '2023-02', '2023-03', '2024-05', '2024-06', '2024-08', '2024-09')
PILOTS = ('2023-01', '2024-07')
BASE = 'https://www.transtats.bts.gov/PREZIP/'
RAW = Path('data/raw/bts')
REGISTRY = Path('docs/source_registry.json')
EXPANDED_LIMIT = 1024**3
RESERVE = 2 * 1024**3


def _unique(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise ValueError(f'Duplicate key: {key}')
        obj[key] = value
    return obj


def read_config(path):
    cfg = json.loads(path.read_text(), object_pairs_hook=_unique)
    if not isinstance(cfg, dict) or set(cfg) != {'enabled'} or not isinstance(cfg['enabled'], dict):
        raise ValueError('Expected a single enabled object')
    for month, flag in cfg['enabled'].items():
        if month not in CANDIDATES or type(flag) is not bool:
            raise ValueError(f'Unsupported month or nonboolean flag: {month}')
    return {m: cfg['enabled'].get(m, False) for m in CANDIDATES}


def stem(month):
    if month not in CANDIDATES + PILOTS:
        raise ValueError(f'Unsupported month: {month}')
    return f'On_Time_Reporting_Carrier_On_Time_Performance_1987_present_{month[:4]}_{int(month[-2:])}'


def matching(path, month):
    return path.stem.replace('(', '').replace(')', '').casefold() == stem(month).casefold()


def local_files(month, july_path=None):
    """Cross-check registry assets and earlier report paths before considering GET."""
    stem(month)
    key = 'bts_ontime_' + month.replace('-', '_')
    rows = [e for e in json.loads(REGISTRY.read_text()) if e['dataset_id'] == key]
    if len(rows) > 1:
        raise ValueError(f'Ambiguous registry: {month}')
    paths = {'.csv': set(), '.zip': set()}
    override = july_path if month == '2024-07' else None
    checked = {}
    if override and (not rows or not rows[0].get('checksum')):
        raise ValueError('July override needs a registered checksum')

    def verify(path, digest):
        if path.is_symlink() or not path.is_file():
            raise FileNotFoundError(f'Unavailable source: {path}')
        absolute = path.resolve()
        if absolute not in checked:
            checked[absolute] = file_sha256(absolute)
        if not digest or checked[absolute] != digest.removeprefix('sha256:'):
            raise ValueError(f'Checksum mismatch: {path}')
        paths[path.suffix.lower()].add(absolute)

    for row in rows:
        for asset in [row, *row.get('assets', [])]:
            if asset.get('local_path'):
                verify(Path(override or asset['local_path']), asset.get('checksum'))
    # Only fall back to historical report locations when no authoritative CSV
    # is registered. A stale experimental report must not eclipse a valid pilot.
    if not paths['.csv']:
        for report in Path('logs/validation').glob('bts*/**/report.json'):
            try:
                receipt = json.loads(report.read_text())
            except json.JSONDecodeError:
                continue
            if (receipt.get('expected_month') == month and receipt.get('sha256')
                    and receipt.get('file_path') and receipt.get('status') == 'quality_checked'):
                verify(Path(override or receipt['file_path']), receipt['sha256'])
    for p in RAW.rglob('*'):
        if any(part.startswith('.stage-') for part in p.parts):
            continue
        suffix = p.suffix.lower()
        if suffix in paths and matching(p, month):
            if p.is_symlink() or not p.is_file():
                raise ValueError(f'Unsafe local candidate: {p}')
            paths[suffix].add(p.resolve())
    if any(len(group) > 1 for group in paths.values()):
        raise ValueError(f'Ambiguous local files: {month}')
    return tuple(next(iter(group), None) for group in paths.values())


def resolve_month(month: str, july_path=None) -> Path:
    csv, _ = local_files(month, july_path)
    if not csv:
        raise FileNotFoundError(f'No local CSV for {month}')
    return csv


def listing_size(html, month):
    # IIS directory index: byte count immediately before the archive anchor.
    links = re.findall(r'''([0-9]+)\s*<a\s+href=["']([^"']+)["']''', html, re.I)
    sizes = [int(n) for n, href in links if urljoin(BASE, href) == BASE + stem(month) + '.zip']
    if len(sizes) != 1 or not 0 < sizes[0] <= EXPANDED_LIMIT:
        raise ValueError('Missing, ambiguous or invalid listing size / URL')
    return sizes[0]


def space(path, required):
    if shutil.disk_usage(path).free < required + RESERVE:
        raise OSError(f'Insufficient free space on {path}; need {required + RESERVE} bytes')


def check_zip(path, root, month):
    with zipfile.ZipFile(path) as z:
        members = z.infolist()
        total = sum(i.file_size for i in members)
        if len(members) > 32 or total > EXPANDED_LIMIT:
            raise ValueError('ZIP exceeds pilot member/size limits')
        csvs = [Path(i.filename) for i in members if i.filename.lower().endswith('.csv')]
        if len(csvs) != 1 or not matching(csvs[0], month):
            raise ValueError('Expected one matching monthly CSV')
        space(root, total)


def extract_month(archive, dest):
    """Only publish fully extracted members; never replace an existing file."""
    if dest.is_symlink():
        raise ValueError('Unsafe extraction directory')
    if dest.exists():
        return reuse_extraction(archive, dest)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix='.stage-') as temp:
        staging = Path(temp) / 'members'
        files = extract_zip(archive, staging, max_bytes=EXPANDED_LIMIT)
        dest.mkdir(exist_ok=False)
        published = []
        for path in files:
            target = dest / path.relative_to(staging)
            target.parent.mkdir(parents=True, exist_ok=True)
            os.link(path, target)
            published.append(target)
        return published


def acquire(month, enabled):
    if month not in CANDIDATES or enabled.get(month) is not True:
        raise ValueError(f'Not enabled: {month}')
    log = Path('logs/acquisition')
    log.mkdir(parents=True, exist_ok=True)
    with (log / f'bts-{month}.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return _acquire(month, log)


def _acquire(month, log):
    name = stem(month) + '.zip'
    url = BASE + name
    run = Path(tempfile.mkdtemp(prefix=f'bts-{month}-', dir=log))
    details = {'month': month, 'url': url, 'started': datetime.now(timezone.utc).isoformat()}
    key = ensure_month(month, BASE, url)
    try:
        csv, archive = local_files(month)
        root = RAW / ('ontime_' + month.replace('-', '_'))
        if root.resolve() != root.absolute():
            raise ValueError('Refusing symlink in acquisition path')
        if not csv:
            root.mkdir(parents=True, exist_ok=True)
            size = None
            if not archive:
                details['listing'] = download(BASE, run / 'listing.html', kind='html',
                                              exact_url=True, max_bytes=8 * 1024**2)
                size = listing_size((run / 'listing.html').read_text(), month)
                details['listed_bytes'] = size
                space(root, size + EXPANDED_LIMIT)
                archive = root / name
            result = download(url, archive, kind='zip', exact_url=True, expected_size=size,
                              max_bytes=size or EXPANDED_LIMIT,
                              preflight=lambda p: check_zip(p, root, month))
            details['archive'] = result
            record_asset(key, result, limitations='Archive only; flight validation pending')
            files = extract_month(archive, root / 'extracted')
            csv = next(p for p in files if p.suffix.lower() == '.csv')
        elif archive and csv.is_relative_to((root / 'extracted').resolve()):
            check_zip(archive, root, month)
            if csv not in [p.resolve() for p in reuse_extraction(archive, root / 'extracted')]:
                raise ValueError('CSV is not an archive member')
        from scripts.utilities.bts_access import validate_file
        report = validate_file(csv, month)
        asset = dict(url=url, local_path=str(csv.resolve()), file_size_bytes=csv.stat().st_size,
                     checksum='sha256:' + report['sha256'], validation_report=str(report['report_path']),
                     reused='archive' not in details, download_date=details.get('archive', {}).get('download_date'))
        details['csv'] = asset
        if report['status'] != 'quality_checked' or not report['source_unchanged']:
            raise ValueError('Validation failed; see report')
        previous = next(e for e in json.loads(REGISTRY.read_text()) if e['dataset_id'] == key)
        if not any(a.get('validation_report') == asset['validation_report']
                   and a.get('checksum') == asset['checksum'] and a.get('status') == 'quality_checked'
                   for a in previous.get('assets', [])):
            record_asset(key, asset, validation=report, limitations='Technical checks only')
        details['status'] = 'quality_checked'
        return details
    except Exception as exc:
        details.update(status='blocked', error=str(exc))
        record_attempt(key, url, str(exc))
        raise
    finally:
        details['finished'] = datetime.now(timezone.utc).isoformat()
        with (run / 'attempt.json').open('x') as stream:
            json.dump(details, stream, indent=2)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--config', type=Path, default=Path('config/bts_months.json'))
    parser.add_argument('--months', nargs='+', choices=CANDIDATES)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--fetch', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    flags = read_config(args.config)
    months = args.months or CANDIDATES
    if len(set(months)) != len(months):
        parser.error('Repeated month')
    if args.fetch and (not args.months or not all(flags[m] for m in months)):
        parser.error('--fetch requires an explicit list of enabled months')
    failed = False
    for month in months:
        try:
            if args.fetch:
                print(json.dumps(acquire(month, flags)))
            else:
                csv, archive = local_files(month)
                print(month, 'enabled' if flags[month] else 'disabled',
                      'reuse CSV' if csv else 'reuse ZIP' if archive else 'missing')
        except Exception as exc:
            print(month, 'blocked:', exc)
            failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
