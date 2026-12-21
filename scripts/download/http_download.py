"""No-clobber public HTTP acquisition and safe ZIP extraction; never authenticate implicitly."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def verify_format(path: Path, kind: str) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError('Empty or missing file')
    with path.open('rb') as stream:
        start = stream.read(4096).lstrip(b'\xef\xbb\xbf \t\r\n').lower()
    if kind != 'html' and (start.startswith((b'<!doctype html', b'<html')) or b'<html' in start[:256]):
        raise ValueError('HTML response is not the requested dataset')
    if kind == 'zip':
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError('ZIP CRC verification failed')
    elif kind == 'parquet':
        import pyarrow.parquet as pq
        pq.read_metadata(path)
    elif kind == 'html' and b'<' not in start:
        raise ValueError('Expected HTML document')
    elif kind not in {'text', 'csv', 'html', 'zip', 'parquet'}:
        raise ValueError(f'Unsupported format: {kind}')


def download(url: str, destination: Path, *, kind: str, expected_sha256: str | None = None,
             max_bytes: int = 1024**3, session=None, method='GET', data=None,
             exact_url=False, expected_size=None, preflight=None) -> dict:
    """Reuse existing files before any network request; atomically publish new files.

    Formats and checksums provide transport/container checks only. CSV schemas
    must be validated separately. Failed partials are retained for diagnosis,
    never promoted as acquired data. A reused file's download_date stays unknown.
    """
    if urlsplit(url).scheme != 'https':
        raise ValueError('Use a confirmed HTTPS source URL')
    destination = Path(destination)
    if destination.is_symlink():
        raise ValueError('Refuse a symlink destination')
    if max_bytes <= 0:
        raise ValueError('max_bytes must be positive')
    def check(path):
        if expected_size is not None and path.stat().st_size != expected_size:
            raise ValueError('File size differs from source listing')
        if preflight:
            preflight(path)
        verify_format(path, kind)

    if destination.exists():
        check(destination)
        checksum = file_sha256(destination)
        if expected_sha256 and checksum != expected_sha256:
            raise ValueError('Existing file checksum differs; source was not overwritten')
        return {'url': url, 'local_path': str(destination.resolve()), 'reused': True,
                'file_size_bytes': destination.stat().st_size, 'checksum': 'sha256:' + checksum,
                'download_date': None, 'transport_verified': False}
    destination.parent.mkdir(parents=True, exist_ok=True)
    owned_session = session is None
    client = session or requests.Session()
    if owned_session:
        retry = Retry(total=2, backoff_factor=1, status_forcelist=[429, 502, 503, 504],
                      allowed_methods=['GET', 'HEAD'])
        client.mount('https://', HTTPAdapter(max_retries=retry))
        client.headers.update({'User-Agent': 'AviationRiskResearch-DataAcquisition/1.0'})
    partial = None
    try:
        options = {'allow_redirects': False} if exact_url else {}
        with client.request(method, url, data=data, stream=True, timeout=(15, 60), **options) as response:
            if exact_url and response.url != url:
                raise ValueError('Unexpected response URL')
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(f'Expected complete HTTP 200, got {response.status_code}')
            if urlsplit(response.url).scheme != 'https':
                raise ValueError('Refuse HTTPS downgrade')
            size = 0
            with tempfile.NamedTemporaryFile(mode='wb', dir=destination.parent,
                                              prefix=destination.name + '.', suffix='.part', delete=False) as stream:
                partial = Path(stream.name)
                for block in response.iter_content(chunk_size=1024 * 1024):
                    size += len(block)
                    if size > max_bytes:
                        raise ValueError('Response exceeds requested maximum size')
                    stream.write(block)
                stream.flush()
                os.fsync(stream.fileno())
            length = response.headers.get('Content-Length')
            if length and not response.headers.get('Content-Encoding') and size != int(length):
                raise ValueError('Incomplete response: Content-Length mismatch')
            check(partial)
            checksum = file_sha256(partial)
            if expected_sha256 and checksum != expected_sha256:
                raise ValueError('Downloaded checksum mismatch; partial retained')
            # Hard-link creation is atomic and fails if another writer created the destination.
            os.link(partial, destination)
            partial.unlink()  # Only this newly created temporary file, never original data.
            return {'url': url, 'final_url': response.url, 'local_path': str(destination.resolve()),
                    'reused': False, 'file_size_bytes': size, 'checksum': 'sha256:' + checksum,
                    'download_date': datetime.now(timezone.utc).isoformat(), 'transport_verified': True,
                    'content_type': response.headers.get('Content-Type')}
    finally:
        if owned_session:
            client.close()


def extract_zip(archive_path: Path, destination: Path, *, max_bytes=2 * 1024**3) -> list[Path]:
    """Validate the entire archive plan before extracting to a NEW directory."""
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError('Extraction destination already exists; reuse/validate existing files instead')
    with zipfile.ZipFile(archive_path) as archive:
        infos = archive.infolist()
        seen = set()
        if sum(i.file_size for i in infos) > max_bytes:
            raise ValueError('Archive expanded size exceeds limit')
        for info in infos:
            name = PurePosixPath(info.filename)
            if (name.is_absolute() or '..' in name.parts or '\\' in info.filename
                    or ':' in info.filename or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError('Unsafe ZIP member path/type')
            key = str(name).casefold()
            if key in seen:
                raise ValueError('Duplicate archive member')
            seen.add(key)
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC verification failed')
        destination.mkdir(parents=True, exist_ok=False)
        result = []
        for info in infos:
            target = destination / info.filename
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as source, target.open('xb') as output:
                while block := source.read(1024 * 1024):
                    output.write(block)
            result.append(target)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--kind', required=True, choices=['zip', 'csv', 'text', 'html', 'parquet'])
    parser.add_argument('--sha256')
    parser.add_argument('--max-bytes', type=int, default=1024**3)
    parser.add_argument('--extract-to', type=Path)
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    if args.manifest.exists():
        parser.error('Manifest already exists; choose a new log filename')
    if args.extract_to and args.extract_to.exists():
        parser.error('Extraction target exists; no download was attempted')
    result = download(args.url, args.destination, kind=args.kind, expected_sha256=args.sha256,
                      max_bytes=args.max_bytes)
    if args.extract_to:
        if args.kind != 'zip':
            parser.error('--extract-to requires --kind zip')
        result['extracted_files'] = [str(p) for p in extract_zip(args.destination, args.extract_to)]
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.manifest.open('x') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
