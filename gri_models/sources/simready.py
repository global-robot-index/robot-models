"""Pinned Hugging Face SimReady datasets, from a local checkout of the published package."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from .resolve import Resolved

MANIFEST = 'com.nvidia.simready.packaging.json'
BOM = 'com.nvidia.simready.packaging.bom.json'


def _checked(package: Path, name: str, digest: str, size: int | None = None) -> Path:
    if not name or '\\' in name or any(p in ('', '.', '..') for p in name.split('/')):
        raise ValueError(f'Invalid package path: {name!r}')
    p = package / name
    if package.resolve() not in p.resolve().parents or not p.is_file() or p.is_symlink():
        raise ValueError(f'Missing or external file: {name}')
    if size is not None and p.stat().st_size != size:
        raise ValueError(f'Wrong size: {name}')
    with p.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'SHA-256 mismatch: {name}')
    return p


def verify_package(package: Path, root: str, digest: str) -> None:
    """Check the pinned manifest, licence, bill of materials, and every layer before opening USD."""
    manifest = json.loads(_checked(package, MANIFEST, digest).read_bytes())
    if manifest.get('license') != 'cc-by-4.0':
        raise ValueError('Expected a CC BY 4.0 SimReady package')
    record, = [r for r in manifest['metadata'] if r['name'] == BOM]
    bom = json.loads(_checked(package, f'.metadata/{BOM}', record['hash']['sha256']).read_bytes())
    files = set()
    for item in bom['items']:
        name = item['relative_path']
        if name in files:
            raise ValueError(f'Duplicate entry: {name}')
        _checked(package, name, item['hash']['sha256'], item['size'])
        files.add(name)
    if root not in files:
        raise ValueError('Root USD missing from bill of materials')
    for p in package.rglob('*'):
        if p.suffix.lower() in ('.usd', '.usda', '.usdc') and p.relative_to(package).as_posix() not in files:
            raise ValueError(f'Unlisted USD layer: {p.name}')


def resolve_dataset(spec: str) -> Resolved:
    m = re.fullmatch(r'([\w-]+)/([\w-]+)@([a-f0-9]{40}):([\w-]+)/([\w./-]+\.usd)!([a-f0-9]{64})', spec)
    if not m:
        raise ValueError('SimReady requires a dataset, exact commit, USD path and manifest SHA-256')
    owner, dataset, commit, folder, root, digest = m.groups()
    repo = f'https://huggingface.co/datasets/{owner}/{dataset}'
    parent = Path(os.environ.get('GRI_HF_DATASETS', Path.home() / '.local/share/gri-source-files/repos'))
    local = parent / f'hf__datasets__{owner}__{dataset}'
    package = local / folder
    verify_package(package, root, digest)
    return Resolved(package / root, 'usd', repo, local, commit, f'{repo}/tree/{commit}/{folder}', None, '')
