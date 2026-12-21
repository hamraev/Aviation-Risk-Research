"""Evidence-based registry updates; keep per-file provenance and failed attempts separate."""
import json
import os
import tempfile
import fcntl
from functools import wraps
from datetime import datetime, timezone
from pathlib import Path

from scripts.download.http_download import file_sha256


def locked(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        registry = Path(kwargs.get('registry', 'docs/source_registry.json'))
        with registry.with_suffix('.json.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return function(*args, **kwargs)
    return wrapper


def _save(path, entries):
    # Replace registry metadata atomically, not raw source files.
    with tempfile.NamedTemporaryFile('w', dir=path.parent, suffix='.tmp', delete=False) as stream:
        json.dump(entries, stream, indent=2)
        stream.write('\n')
        temporary = stream.name
    os.replace(temporary, path)


@locked
def ensure_month(month, source, url, *, registry=Path('docs/source_registry.json')):
    """Initialize a per-month BTS entry once, without replacing any evidence."""
    key = 'bts_ontime_' + month.replace('-', '_')
    entries = json.loads(registry.read_text())
    if not any(row['dataset_id'] == key for row in entries):
        entries.append(dict(dataset_id=key, dataset_name=f'BTS Reporting Carrier On-Time Performance — {month}',
                            source_organization='BTS', source_url=source, download_url=url,
                            access_method='Public PREZIP archive', historical_coverage=month,
                            granularity='Flight-level', local_path=None, file_size_bytes=None,
                            record_count=None, column_count=None, download_date=None,
                            validation_date=None, checksum=None, status='identified',
                            limitations='Awaiting acquisition and validation'))
        _save(registry, entries)
    return key


@locked
def record_asset(dataset_id, manifest, *, validation=None, limitations=None,
                 registry=Path('docs/source_registry.json'), documentation=Path('docs/data_acquisition.md')):
    path = Path(manifest['local_path'])
    if not path.is_file() or manifest['checksum'] != 'sha256:' + file_sha256(path):
        raise ValueError('Cannot register absent or checksum-mismatched acquisition')
    entries = json.loads(registry.read_text())
    entry = next(e for e in entries if e['dataset_id'] == dataset_id)
    asset = dict(manifest)
    asset['recorded_at'] = datetime.now(timezone.utc).isoformat()
    asset['status'] = 'downloaded'
    if validation:
        if validation.get('sha256') != manifest['checksum'].removeprefix('sha256:'):
            raise ValueError('Validation does not match the acquired bytes')
        if validation.get('status') == 'quality_checked' and validation.get('source_unchanged'):
            asset['status'] = 'quality_checked'
        for key in ['record_count', 'column_count', 'validation_date']:
            asset[key] = validation.get(key)
        asset['validation_status'] = validation.get('status')
    previous = {k: entry.get(k) for k in ['local_path','file_size_bytes','checksum','download_date',
                                          'validation_date','record_count','column_count','status']}
    assets = entry.setdefault('assets', [])
    if previous['local_path'] and not assets:
        assets.append(previous)
    matched = next((a for a in assets if a['local_path'] == asset['local_path']), None)
    if matched:
        if matched.get('checksum') and matched['checksum'] != asset['checksum']:
            raise ValueError('Registered source changed; record a new version/path instead')
        asset['download_date'] = asset.get('download_date') or matched.get('download_date')
        if not validation and matched.get('status') in {'schema_verified', 'quality_checked'}:
            # Same bytes retain earlier validation evidence on a no-download replay.
            for key in ['status','validation_date','record_count','column_count','validation_report','validation_status']:
                if key in matched:asset[key]=matched[key]
        matched.update(asset)
    else:
        assets.append(asset)
    preserve_validated_primary = (manifest.get('reused') and entry.get('status')=='quality_checked'
                                  and asset['status']=='downloaded' and entry.get('checksum')!=asset['checksum'])
    if not preserve_validated_primary:
        for key in ['local_path','file_size_bytes','checksum','download_date','validation_date','record_count','column_count']:
            entry[key] = asset.get(key)
        entry['status'] = asset['status']
        entry['download_url'] = manifest.get('url',entry.get('download_url'))
        entry['access_method'] = manifest.get('access_method', 'Public HTTPS; existing files reused without network access')
    if limitations:
        entry['limitations'] = limitations
    _save(registry, entries)
    with documentation.open('a') as stream:
        stream.write(f"\n- Acquisition evidence {asset['recorded_at']}: `{dataset_id}` — `{asset['local_path']}`; "
                     f"{asset['file_size_bytes']} bytes; `{asset['checksum']}`; status `{asset['status']}`. "
                     f"Reused existing file: {asset.get('reused', False)}. Per-file metadata is retained in the registry.\n")
    return asset


@locked
def record_attempt(dataset_id, url, reason, *, registry=Path('docs/source_registry.json')):
    entries = json.loads(registry.read_text())
    entry = next(e for e in entries if e['dataset_id']==dataset_id)
    entry.setdefault('acquisition_attempts',[]).append({'checked_at':datetime.now(timezone.utc).isoformat(),
        'url':url,'outcome':'blocked','reason':reason})
    if not entry.get('local_path'):
        entry['status']='blocked'
        entry['limitations']=reason
    _save(registry,entries)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset-id',required=True)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--validation',type=Path)
    parser.add_argument('--limitations')
    args=parser.parse_args()
    manifest=json.loads(args.manifest.read_text())
    validation=json.loads(args.validation.read_text()) if args.validation else None
    result=record_asset(args.dataset_id,manifest,validation=validation,limitations=args.limitations)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
