from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.error import URLError

from PIL import Image
from gri_models.review import evidence, run

MANDATORY = ('front', 'perspective', 'parts')

PAGE = b'<html id="model3d"><body>/models/k--v1.glb</body></html>'
GLB = b'\x00glb'


class HttpQueue:
    """Feed canned (code, raw) responses, or exceptions, to run._http in call order."""

    def __init__(self, items):
        self.items = list(items)

    def __call__(self, method, url, body=None, headers=None, timeout=60):
        if not self.items:
            return (200, b'')
        item = self.items.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


class FakeState:
    def __init__(self, meta):
        self.meta = meta

    def rest(self, method, url, body=None):
        if 'asset_versions' in url and 'meta' in url:
            return [{'meta': self.meta}] if self.meta is not None else []
        return []


def _smoke_setup(monkeypatch, tmp_path, http_items, meta=None):
    monkeypatch.setattr(run, 'ROOT', tmp_path)
    monkeypatch.setattr(run.time, 'sleep', lambda *a: None)
    monkeypatch.setattr(run, '_http', HttpQueue(http_items))
    rob = tmp_path / 'robots' / 'k'
    rob.mkdir(parents=True)
    (rob / 'model.glb').write_bytes(GLB)
    monkeypatch.setattr(run, 'state', FakeState(meta))


def _png(path: Path, size=(800, 800)) -> None:
    Image.new('RGB', size, (10, 20, 30)).save(path, 'PNG')


def _make_renders(rd: Path, names=MANDATORY, empty=(), corrupt=()) -> None:
    rd.mkdir(parents=True, exist_ok=True)
    for name in names:
        p = rd / f'{name}.png'
        if name in corrupt:
            p.write_bytes(b'not a png image')
        elif name in empty:
            p.write_bytes(b'')
        else:
            _png(p)


def test_packet_renders_valid_rejects_missing_renders_dir(tmp_path):
    out = tmp_path / 'packet'
    out.mkdir()
    assert not evidence.packet_renders_valid(out)


def test_packet_renders_valid_rejects_missing_one_mandatory_render(tmp_path):
    out = tmp_path / 'packet'
    _make_renders(out / 'renders', names=('front', 'perspective'))  # parts missing
    assert not evidence.packet_renders_valid(out)


def test_packet_renders_valid_rejects_empty_render_file(tmp_path):
    out = tmp_path / 'packet'
    _make_renders(out / 'renders', empty=('parts',))
    assert not evidence.packet_renders_valid(out)


def test_packet_renders_valid_rejects_corrupt_render_file(tmp_path):
    out = tmp_path / 'packet'
    _make_renders(out / 'renders', corrupt=('perspective',))
    assert not evidence.packet_renders_valid(out)


def test_packet_renders_valid_accepts_all_mandatory_valid_renders(tmp_path):
    out = tmp_path / 'packet'
    _make_renders(out / 'renders')
    assert evidence.packet_renders_valid(out)


def test_packet_renders_valid_ignores_optional_renders_being_absent(tmp_path):
    out = tmp_path / 'packet'
    _make_renders(out / 'renders')  # only the three mandatory renders exist
    assert evidence.packet_renders_valid(out)


def test_fresh_rejects_packet_with_invalid_renders(monkeypatch, tmp_path):
    """A packet whose mandatory renders are missing/invalid is not fresh, so
    visual review is never run on it (no wasted cloud reviewer call)."""
    monkeypatch.setattr(run, 'ROOT', tmp_path)
    key = 'k'
    rev = tmp_path / 'review' / key
    rev.mkdir(parents=True)
    (rev / 'facts.json').write_text('{}')  # no model_version -> mtime branch
    (rev / 'sheet.png').write_bytes(b'sheet')
    rob = tmp_path / 'robots' / key
    rob.mkdir(parents=True)
    (rob / 'model.glb').write_bytes(b'glb')  # exists for stat
    os.utime(rev / 'sheet.png', (time.time() + 100, time.time() + 100))

    assert not run.fresh(key)  # no renders at all

    _make_renders(rev / 'renders')
    assert run.fresh(key)  # valid mandatory renders -> fresh

    (rev / 'renders' / 'parts.png').write_bytes(b'')  # invalidate one mandatory render
    assert not run.fresh(key)  # no longer fresh


def test_smoke_transient_page_exception_then_passes(monkeypatch, tmp_path):
    _smoke_setup(monkeypatch, tmp_path, [
        URLError('SSL handshake timeout'),   # attempt 1 page transport failure -> retry
        (200, PAGE),                          # attempt 2 page ok
        (200, GLB),                           # GLB ok
        (200, b'preview'),                    # preview ok
        (200, b'front'),                      # front ok
    ], {'preview_url': 'http://p', 'front_url': 'http://f'})
    assert run.smoke('https://example.com', 'k', 'k', 'v1') is None


def test_photo_smoke_requires_preview_without_scale_lineup(monkeypatch, tmp_path):
    _smoke_setup(monkeypatch, tmp_path, [(200, PAGE), (200, GLB), (200, b'preview')],
                 {'origin': 'photo-illustration', 'preview_url': 'http://p'})
    assert run.smoke('https://example.com', 'k', 'k', 'v1') is None


def test_smoke_release_image_exception_then_passes(monkeypatch, tmp_path):
    _smoke_setup(monkeypatch, tmp_path, [
        (200, PAGE),                          # attempt 1 page ok
        (200, GLB),                           # attempt 1 GLB ok
        URLError('preview connection reset'), # attempt 1 release-files preview fails -> retry
        (200, PAGE),                          # attempt 2 page ok
        (200, GLB),                           # attempt 2 GLB ok
        (200, b'preview'),                    # attempt 2 preview ok
        (200, b'front'),                      # attempt 2 front ok
    ], {'preview_url': 'http://p', 'front_url': 'http://f'})
    assert run.smoke('https://example.com', 'k', 'k', 'v1') is None


def test_smoke_exhausted_failure_returns_error(monkeypatch, tmp_path):
    _smoke_setup(monkeypatch, tmp_path, [(500, b'')] * 6)
    err = run.smoke('https://example.com', 'k', 'k', 'v1')
    assert err == 'robot page HTTP 500'


def test_flush_unexpected_smoke_exception_calls_rollback(monkeypatch, tmp_path):
    calls = []

    def fake_service(site, key, action, version=None, reason=None, refresh=True):
        calls.append((action, key, reason))
        return {'ok': True, 'message': 'rolled back'}

    monkeypatch.setattr(run, 'service', fake_service)
    monkeypatch.setattr(run.time, 'sleep', lambda *a: None)
    monkeypatch.setattr(run, 'smoke',
                        lambda site, key, slug, v: (_ for _ in ()).throw(RuntimeError('boom')))
    ctx = {'site': 'https://example.com', 'cfg': {}, 'budget': 1, 'publish': False,
           'batch': [('k', 'k', 'v1')]}
    run._flush(ctx)
    assert calls[-1] == ('rollback', 'k',
                         'smoke test failed: unexpected smoke error: RuntimeError: boom')
