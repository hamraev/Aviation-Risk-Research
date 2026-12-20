"""Validate registry schema and status vocabulary without changing acquisition status."""
import argparse
import json
from pathlib import Path

FIELDS = {'dataset_id', 'dataset_name', 'source_organization', 'source_url', 'download_url',
          'access_method', 'historical_coverage', 'granularity', 'local_path', 'file_size_bytes',
          'record_count', 'column_count', 'download_date', 'validation_date', 'checksum',
          'status', 'limitations'}
STATUSES = {'identified', 'documentation_verified', 'download_started', 'downloaded',
            'schema_verified', 'quality_checked', 'blocked', 'unavailable'}


def check_registry(entries):
    ids = set()
    for entry in entries:
        if not FIELDS <= entry.keys():
            raise ValueError(f'Missing fields: {FIELDS - entry.keys()}')
        if entry['dataset_id'] in ids or entry['status'] not in STATUSES:
            raise ValueError(f'Invalid ID/status: {entry["dataset_id"]}')
        ids.add(entry['dataset_id'])
        for key in ['file_size_bytes', 'record_count', 'column_count']:
            if entry[key] is not None and (type(entry[key]) is not int or entry[key] < 0):
                raise ValueError(f'Invalid {key}')
        for key in ['source_url', 'download_url']:
            if entry[key] is not None and not entry[key].startswith('https://'):
                raise ValueError(f'Invalid {key}')
        if entry['status'] in {'downloaded', 'schema_verified', 'quality_checked'}:
            if not entry['local_path'] or not Path(entry['local_path']).is_file():
                raise ValueError(f'Acquired file missing: {entry["dataset_id"]}')
        for asset in entry.get('assets', []):
            if not asset.get('local_path') or not Path(asset['local_path']).is_file():
                raise ValueError(f'Registered asset missing: {asset.get("local_path")}')
            if asset.get('status') not in STATUSES:
                raise ValueError('Invalid per-file acquisition status')
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registry', type=Path, nargs='?', default=Path('docs/source_registry.json'))
    args = parser.parse_args()
    print(f'Valid source registry entries: {check_registry(json.loads(args.registry.read_text()))}')


if __name__ == '__main__':
    main()
