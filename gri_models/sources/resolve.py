"""Turn a catalog source string into a local file + provenance.

  menagerie:<folder>/<file.xml>        google-deepmind/mujoco_menagerie at MENAGERIE_COMMIT (sparse clone in
                                       cache/menagerie, or $GRI_MENAGERIE, or ../menagerie when present)
  rd:<module>[:<file relative to repo>] robot_descriptions.py module (cloned to ~/.cache/robot_descriptions)
  git:<url>@<ref>:<path>               any public git repo (cloned to cache/git/)
  git:<url>@<commit>:<zip>!<urdf>      URDF package in a ZIP committed by the publisher
  roszip:<https-url>@<sha256>!<urdf>   maker's package, saved as cache/downloads/<sha256>.zip
  simready:<owner>/<dataset>@<commit>:<package>/<root.usd>!<manifest-sha256>  pinned local HF dataset
  file:<path>                          local file (maker submissions, CAD exports, reconstructions)
"""
from __future__ import annotations

import hashlib
import importlib
import os
import re
import subprocess
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path

from ..policy import detect_spdx

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'cache'
MENAGERIE_URL = 'https://github.com/google-deepmind/mujoco_menagerie'
MENAGERIE_COMMIT = '79a68d43c43bf2a2b281495be4c0fe7759506db2'
# GRI's own machine keeps a shared sparse clone next to the repository; a fresh checkout gets its own.
MEN = Path(os.environ.get('GRI_MENAGERIE') or (ROOT.parent / 'menagerie' if (ROOT.parent / 'menagerie' / '.git').is_dir()
                                                else CACHE / 'menagerie'))


@dataclass
class Resolved:
    path: Path              # model file (xml / urdf / glb ...)
    fmt: str                # mjcf | urdf | xacro | mesh
    repo_url: str
    repo_dir: Path
    commit: str
    page_url: str           # human-readable link to the source folder
    license_file: Path | None
    license_text: str
    mesh_dir: Path | None = None
    xacro_args: dict | None = None      # defaults published with the source (robot_descriptions XACRO_ARGS)
    packages: dict | None = None        # extra ROS package name -> folder for $(find) / package://
    archive_path: str | None = None
    archive_member: str | None = None
    archive_sha256: str | None = None


def input_format(res: Resolved, opts: dict) -> str:
    """Some ROS packages put a Xacro template in a file ending in .urdf."""
    if res.fmt == 'urdf' and opts.get('expand_xacro') is True:
        return 'xacro'
    return res.fmt


def _git(args, cwd):
    return subprocess.run(['git', *args], cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def _license(start: Path, stop: Path) -> Path | None:
    d = start if start.is_dir() else start.parent
    while True:
        for n in ('LICENSE', 'LICENSE.txt', 'LICENSE.md', 'LICENCE', 'COPYING', 'license.txt'):
            if (d / n).is_file():
                return d / n
        if d == stop or d == d.parent:
            return None
        d = d.parent


def _fmt(p: Path) -> str:
    s = p.suffix.lower()
    if s == '.xml':
        return 'mjcf'
    if s == '.urdf':
        return 'urdf'
    if s == '.xacro' or p.name.endswith('.urdf.xacro'):
        return 'xacro'
    if s in ('.step', '.stp', '.zip'):
        return 'step'
    return 'mesh'


def _checked(name: str) -> str:
    if not name or '\\' in name or ':' in name or any(p in ('', '.', '..') for p in name.split('/')):
        raise ValueError(f'Invalid archive path: {name!r}')
    return name


def _archive_urdf(repo: Path, url: str, commit: str, sub: str) -> Resolved:
    """Keep the Git path and the selected package member distinct in the evidence."""
    archive, _, member = sub.partition('!')
    if not _checked(archive).lower().endswith('.zip') or not _checked(member).lower().endswith('.urdf'):
        raise ValueError('Expected a ZIP and an exact URDF member')
    path = repo / archive
    if path.is_symlink() or repo.resolve() not in path.resolve().parents:
        raise ValueError('ZIP must be a regular file in the repository')
    if _git(['hash-object', '--no-filters', '--', archive], repo) != _git(['rev-parse', f'{commit}:{archive}'], repo):
        raise ValueError('ZIP does not match the pinned Git blob')
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    url = url.removesuffix('.git')
    return _unpack_urdf(path, digest, member, url, commit, f'{url}/blob/{commit}/{archive}', archive)


def _downloaded_urdf(spec: str) -> Resolved:
    """The URL credits the publisher. Never download or execute the contents during a build."""
    match = re.fullmatch(r'(https://[a-zA-Z0-9.-]+/[\w./-]+\.zip)@([0-9a-f]{64})!(.+)', spec)
    if not match:
        raise ValueError('Expected an HTTPS ZIP, pinned SHA-256 and exact URDF member')
    url, digest, member = match.groups()
    if not _checked(member).lower().endswith('.urdf'):
        raise ValueError('Expected a URDF package member')
    path = CACHE / 'downloads' / f'{digest}.zip'
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Save {url} as {path} before building')
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError('Downloaded ROS ZIP does not match the pinned SHA-256')
    return _unpack_urdf(path, digest, member, url, digest, url, url.rsplit('/', 1)[1])


def _unpack_urdf(path: Path, digest: str, member: str, url: str, commit: str, page: str, archive: str) -> Resolved:
    root = CACHE / 'archives' / digest
    if not root.is_dir():
        root.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory(dir=root.parent) as tmp:
            files = z.infolist()
            if len(files) > 10000 or sum(x.file_size for x in files) > 512 * 1024**2:
                raise ValueError('URDF package exceeds extraction limits')
            seen = set()
            for item in files:
                name = _checked(item.filename.removesuffix('/')).casefold()
                if name in seen or (item.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError(f'Duplicate or symbolic link in URDF package: {item.filename}')
                seen.add(name)
            if member not in z.namelist():
                raise ValueError(f'No URDF member {member}')
            z.extractall(tmp)
            try:
                Path(tmp).rename(root)
            except OSError:
                if not root.is_dir():  # another resolver may have finished first
                    raise
    model = root / member
    if not model.is_file() or root.resolve() not in model.resolve().parents:
        raise ValueError(f'Missing URDF in extracted package: {member}')
    lic = _license(model, root)
    return Resolved(model, 'urdf', url, root, commit, page, lic,
                    lic.read_text() if lic else '', root, archive_path=archive,
                    archive_member=member, archive_sha256=digest)


def resolve(src: str) -> Resolved:
    kind, _, rest = src.partition(':')
    if kind == 'roszip':
        return _downloaded_urdf(rest)
    if kind == 'simready':
        from .simready import resolve_dataset
        return resolve_dataset(rest)
    if kind == 'menagerie':
        folder = rest.split('/')[0]
        if not (MEN / '.git').is_dir():
            MEN.parent.mkdir(parents=True, exist_ok=True)
            _git(['clone', '-q', '--filter=blob:none', '--sparse', MENAGERIE_URL + '.git', str(MEN)], MEN.parent)
            _git(['checkout', '-q', MENAGERIE_COMMIT], MEN)
        if not (MEN / folder).is_dir():
            _git(['sparse-checkout', 'add', folder], MEN)
        p = MEN / rest
        lic = _license(p, MEN)
        return Resolved(p, 'mjcf', 'https://github.com/google-deepmind/mujoco_menagerie', MEN, _git(['rev-parse', 'HEAD'], MEN),
                        f'https://github.com/google-deepmind/mujoco_menagerie/tree/main/{folder}', lic,
                        lic.read_text(errors='ignore') if lic else '')
    if kind == 'rd':
        mod, _, sub = rest.partition(':')
        m = importlib.import_module(f'robot_descriptions.{mod}')
        repo = Path(m.REPOSITORY_PATH)
        p = repo / sub if sub else Path(getattr(m, 'MJCF_PATH', None) or getattr(m, 'URDF_PATH', None) or m.XACRO_PATH)
        url = _git(['remote', 'get-url', 'origin'], repo).removesuffix('.git')
        commit = _git(['rev-parse', 'HEAD'], repo)
        lic = _license(p, repo)
        rel = p.parent.relative_to(repo)
        return Resolved(p, _fmt(p), url, repo, commit, f'{url}/tree/{commit[:12]}/{rel}', lic,
                        lic.read_text(errors='ignore') if lic else '', Path(getattr(m, 'PACKAGE_PATH', repo)),
                        dict(getattr(m, 'XACRO_ARGS', None) or {}), dict(getattr(m, 'XACRO_PACKAGE_PATHS', None) or {}))
    if kind == 'git':
        m = re.match(r'(.+?)@([^:]+):(.*)$', rest)  # empty path = repository root (e.g. a package at the root)
        url, ref, sub = m.groups()
        d = CACHE / 'git' / re.sub(r'[^a-z0-9]+', '-', url.lower()).strip('-')
        if not d.exists():
            d.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(['git', 'clone', '--filter=blob:none', '-q', url, str(d)], check=True)
        # A family batch reads many models at the same immutable pin. Avoid
        # competing for Git's index lock on every read of that checkout.
        if not re.fullmatch(r'[0-9a-f]{40}', ref) or _git(['rev-parse', 'HEAD'], d) != ref:
            _git(['checkout', '-q', ref], d)
        p = d / sub
        lic = _license(p, d)
        commit = _git(['rev-parse', 'HEAD'], d)
        if re.fullmatch(r'[0-9a-f]{40}', ref) and commit != ref:
            raise RuntimeError(f'Expected {ref} in {d}, found {commit}')
        if '.zip!' in sub.lower():
            if not re.fullmatch(r'[0-9a-f]{40}', ref):
                raise ValueError('Archived URDF sources require a full Git commit')
            return _archive_urdf(d, url, commit, sub)
        return Resolved(p, _fmt(p), url.removesuffix('.git'), d, commit,
                        f"{url.removesuffix('.git')}/tree/{commit[:12]}/{Path(sub).parent}", lic,
                        lic.read_text(errors='ignore') if lic else '', d)
    if kind == 'file':
        p = Path(rest).expanduser()
        lic = _license(p, p.parent)
        return Resolved(p, _fmt(p), '', p.parent, '', '', lic, lic.read_text(errors='ignore') if lic else '')
    raise ValueError(f'unknown source {src}')


def spdx_of(r: Resolved, declared: str | None = None) -> str | None:
    """Licence read from the file next to the model; the catalog's declared value wins when given."""
    return declared or detect_spdx(r.license_text)
