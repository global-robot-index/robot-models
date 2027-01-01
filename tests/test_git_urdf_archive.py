"""Offline tests for resolving URDF packages inside ZIPs committed to Git.

Uses a real local git repository in a temporary cache so no network is touched.
"""
from __future__ import annotations

import hashlib
import io
import subprocess
import zipfile
from pathlib import Path

import pytest

from gri_models.sources import resolve as R

URL = 'https://github.com/example/robots'
REPO_DIR = 'https-github-com-example-robots'
URDF = b'<robot name="right"><link name="base"/></robot>\n'
STL = b'STL-CONTENT'
LICENSE = 'MIT License\n\nCopyright (c) 2026 Example Robots\n'


def _zip_bytes(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in members.items():
            z.writestr(name, data)
    return buf.getvalue()


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ['git', *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


def _fake_repo(cache: Path, zip_bytes: bytes) -> str:
    """Commit the ZIP into a throwaway local clone at the expected cache path."""
    repo = cache / 'git' / REPO_DIR
    (repo / 'downloads').mkdir(parents=True)
    (repo / 'downloads' / 'Robot.zip').write_bytes(zip_bytes)
    _git(repo, 'init', '-q')
    _git(repo, 'add', 'downloads')
    _git(repo, '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
         'commit', '-q', '-m', 'test')
    return _git(repo, 'rev-parse', 'HEAD')


def test_zip_urdf_resolves_with_provenance(tmp_path: Path, monkeypatch) -> None:
    sha = _fake_repo(tmp_path, _zip_bytes({
        'robot/urdf/right.urdf': URDF,
        'robot/meshes/part.STL': STL,
        'robot/LICENSE': LICENSE.encode(),
    }))
    monkeypatch.setattr(R, 'CACHE', tmp_path)

    r = R.resolve(f'git:{URL}@{sha}:downloads/Robot.zip!robot/urdf/right.urdf')

    assert r.path.read_bytes() == URDF
    assert (r.path.parent / '../meshes/part.STL').resolve().read_bytes() == STL
    assert r.fmt == 'urdf'
    assert r.commit == sha
    assert r.license_text == LICENSE
    assert r.archive_path == 'downloads/Robot.zip'
    assert r.archive_member == 'robot/urdf/right.urdf'


def test_zip_slip_member_rejected_and_no_file_written(tmp_path: Path, monkeypatch) -> None:
    sha = _fake_repo(tmp_path, _zip_bytes({
        'robot/urdf/right.urdf': URDF,
        '../escape.txt': b'escaped',
    }))
    monkeypatch.setattr(R, 'CACHE', tmp_path)

    with pytest.raises(ValueError):
        R.resolve(f'git:{URL}@{sha}:downloads/Robot.zip!robot/urdf/right.urdf')

    assert not (tmp_path / 'escape.txt').exists()
    assert list(tmp_path.rglob('escape.txt')) == []


def test_maker_download_rechecks_bytes_even_after_extraction(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(R, 'CACHE', tmp_path)
    url = 'https://example.org/arm/ws.zip'
    data = _zip_bytes({'src/robot/urdf/right.urdf': URDF, 'src/robot/meshes/part.STL': STL})
    digest = hashlib.sha256(data).hexdigest()
    path = tmp_path / 'downloads' / f'{digest}.zip'
    path.parent.mkdir()
    path.write_bytes(data)
    src = f'roszip:{url}@{digest}!src/robot/urdf/right.urdf'
    r = R.resolve(src)
    assert r.page_url == url and r.archive_sha256 == digest
    assert r.path.read_bytes() == URDF
    assert (r.path.parent.parent / 'meshes/part.STL').read_bytes() == STL
    with pytest.raises(ValueError):
        R.resolve(src.replace('!src/', '!../src/'))
    path.write_bytes(_zip_bytes({'src/robot/urdf/right.urdf': b'other variant'}))
    with pytest.raises(ValueError, match='pinned SHA-256'):
        R.resolve(src)


def test_bare_urdf_card_retains_exceptions_and_requires_exact_pin(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from gri_models.review import evidence

    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    data = b'---\nlicense: apache-2.0\n---\nExceptions: some resources have their own terms.\n'
    sha = hashlib.sha256(data).hexdigest()
    path = tmp_path / 'cache' / 'downloads' / f'{sha}.txt'
    path.parent.mkdir(parents=True)
    path.write_bytes(data)
    repo = 'https://huggingface.co/datasets/maker/project'
    pin = 'a' * 40
    r = SimpleNamespace(repo_url=f'{repo}/resolve/{pin}/v3/robot.zip')
    name, url = evidence.dataset_card(r, sha, 'Apache-2.0', tmp_path)
    assert url == f'{repo}/raw/{pin}/README.md' and (tmp_path / name).read_bytes() == data
    with pytest.raises(ValueError, match='declaration'):
        evidence.dataset_card(r, sha, 'MIT', tmp_path)
    path.write_bytes(data.split(b'Exceptions:')[0])
    with pytest.raises(ValueError, match='differs'):
        evidence.dataset_card(r, sha, 'Apache-2.0', tmp_path)
    r.repo_url = f'{repo}/resolve/main/v3/robot.zip'
    with pytest.raises(ValueError, match='pinned dataset'):
        evidence.dataset_card(r, sha, 'Apache-2.0', tmp_path)
