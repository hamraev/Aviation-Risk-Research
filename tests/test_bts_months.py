"""No live requests: the fake server runs entirely in memory."""
import io
import json
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from scripts.download import bts_months as bts
from scripts.utilities.check_source_registry import check_registry

MONTH = '2022-11'
NAME = bts.stem(MONTH)
URL = bts.BASE + NAME + '.zip'


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path('docs').mkdir()
    bts.REGISTRY.write_text('[]')
    monkeypatch.setattr(bts.shutil, 'disk_usage', lambda path: SimpleNamespace(free=8 * 1024**3))
    network = Mock(side_effect=AssertionError('unexpected network'))
    monkeypatch.setattr(requests.Session, 'request', network)
    return network


def test_all_disabled():
    cfg = bts.read_config(Path('config/bts_months.json'))
    assert len(cfg) == 8 and not any(cfg.values())


@pytest.mark.parametrize('data', ['{"2022-11":true,"2022-11":false}', '{"2022-11":1}',
                                  '{"2023-01":true}', '{"2024-07":true}', '{"other":true}'])
def test_invalid_config(isolated, data):
    path = Path('cfg')
    path.write_text('{"enabled":' + data + '}')
    with pytest.raises(ValueError):
        bts.read_config(path)


def test_dry_run_and_permissions(isolated):
    path = Path('cfg')
    path.write_text('{"enabled":{"2022-11":true}}')
    argv = ['--config', str(path)]
    before = list(Path('.').rglob('*'))
    assert bts.main(argv) == 0
    assert list(Path('.').rglob('*')) == before
    for args in [[], ['--months', '2023-01'], ['--months', '2022-12'],
                 ['--months', MONTH, MONTH], ['--months', MONTH, '2022-12']]:
        with pytest.raises(SystemExit):
            bts.main(argv + ['--fetch'] + args)
    isolated.assert_not_called()


def test_july_override_checks_registered_bytes(isolated):
    path = Path('july.csv')
    path.write_text('a')
    bts.REGISTRY.write_text(json.dumps([dict(dataset_id='bts_ontime_2024_07', local_path='gone.csv',
                                             checksum='sha256:' + bts.file_sha256(path))]))
    assert bts.resolve_month('2024-07', path) == path.resolve()
    path.write_text('b')
    with pytest.raises(ValueError, match='Checksum'):
        bts.resolve_month('2024-07', path)


def test_ambiguous_local_files(isolated):
    for folder in ['a', 'b']:
        path = bts.RAW / folder / (NAME + '.csv')
        path.parent.mkdir(parents=True)
        path.write_text('original')
    with pytest.raises(ValueError, match='Ambiguous'):
        bts.acquire(MONTH, {MONTH: True})
    isolated.assert_not_called()


def archive():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr(NAME + '.csv', 'sample row')
        z.writestr('readme.html', 'source notes')
    return buf.getvalue()


def response(url, body, status=200):
    result = requests.Response()
    result.url, result.status_code = url, status
    result._content, result._content_consumed = body, True
    return result


def setup_server(network, body, size=None):
    listing = f'<pre> {size or len(body)} <A HREF="/PREZIP/{NAME}.zip">file</A></pre>'
    network.side_effect = [response(bts.BASE, listing.encode()), response(URL, body)]


def test_download_restart_and_unchanged_reuse(isolated, monkeypatch):
    from scripts.utilities import bts_access
    setup_server(isolated, archive())

    def fake_profile(path, month):
        assert path.read_text() == 'sample row' and month == MONTH
        return dict(status='quality_checked', sha256=bts.file_sha256(path), source_unchanged=True,
                    report_path='mock.json', record_count=1, column_count=1)

    monkeypatch.setattr(bts_access, 'validate_file', fake_profile)
    original = bts.record_asset
    monkeypatch.setattr(bts, 'record_asset', Mock(side_effect=OSError('interrupted')))
    with pytest.raises(OSError, match='interrupted'):
        bts.acquire(MONTH, {MONTH: True})
    monkeypatch.setattr(bts, 'record_asset', original)
    for _ in range(2):
        assert bts.acquire(MONTH, {MONTH: True})['status'] == 'quality_checked'
    assert isolated.call_count == 2
    assert all(not call.kwargs['allow_redirects'] for call in isolated.call_args_list)
    entries = json.loads(bts.REGISTRY.read_text())
    assert check_registry(entries) == 1 and len(entries[0]['assets']) == 2
    assert len(entries[0]['acquisition_attempts']) == 1
    assert bts.resolve_month(MONTH).read_text() == 'sample row'


@pytest.mark.parametrize('failure', ['crc', 'size', 'redirect', 'space', 'listing'])
def test_transfer_guards(isolated, monkeypatch, failure):
    body = archive()
    if failure == 'crc':
        body = body.replace(b'sample row', b'broken row')
    setup_server(isolated, body, len(body) + (failure == 'size'))
    if failure == 'space':
        monkeypatch.setattr(bts.shutil, 'disk_usage', lambda path: SimpleNamespace(free=1))
    if failure == 'redirect':
        isolated.side_effect = [response(bts.BASE, b'', 302)]
    if failure == 'listing':
        isolated.side_effect = [response(bts.BASE, b'<a href="https://example.org/">another site</a>')]
    with pytest.raises((ValueError, OSError, zipfile.BadZipFile)):
        bts.acquire(MONTH, {MONTH: True})
    assert not list(bts.RAW.rglob('*.zip'))
    assert json.loads(bts.REGISTRY.read_text())[0]['status'] == 'blocked'
    assert next(Path('logs').rglob('attempt.json')).is_file()


def test_retry_policy(isolated, monkeypatch):
    # Check the actual adapter mounted for both GETs, without opening sockets.
    def intercept(session, method, url, **kwargs):
        retry = session.get_adapter(url).max_retries
        assert retry.total == 2 and retry.backoff_factor > 0
        assert retry.is_retry('GET', 503) and not retry.is_retry('GET', 404)
        raise requests.ConnectionError('mock unavailable')

    monkeypatch.setattr(requests.Session, 'request', intercept)
    with pytest.raises(requests.ConnectionError):
        bts.acquire(MONTH, {MONTH: True})
