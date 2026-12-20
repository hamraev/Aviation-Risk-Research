"""Inventory repository files without modifying datasets; optionally verify a snapshot."""
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def inventory(root):
    files = []
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != '.git' and not d.startswith('.venv')
                         and d not in {'__pycache__', '.pytest_cache', 'logs'})
        for name in sorted(names):
            path = Path(base) / name
            rel = path.relative_to(root)
            if path.is_symlink():
                continue
            item = {'path': rel.as_posix(), 'file_size_bytes': path.stat().st_size,
                    'format': path.suffix.lower().lstrip('.') or 'no_extension'}
            if rel.parts[0] == 'data' and name != '.gitkeep':
                item['sha256'] = digest(path)
            files.append(item)
    return {'inspected_at': datetime.now(timezone.utc).isoformat(),
            'excluded_directories': ['.git', '.venv*', '__pycache__', '.pytest_cache', 'logs'],
            'root': str(root), 'files': files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--output', type=Path)
    parser.add_argument('--verify', type=Path, help='Verify data checksums from an earlier inventory')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.verify:
        snapshot = json.loads(args.verify.read_text())
        checked = 0
        for item in snapshot['files']:
            if 'sha256' in item:
                assert digest(root / item['path']) == item['sha256'], item['path']
                checked += 1
        print(f'Unchanged data files verified: {checked}')
    else:
        result = inventory(root)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open('x') as stream:
                json.dump(result, stream, indent=2)
                stream.write('\n')
        else:
            print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
