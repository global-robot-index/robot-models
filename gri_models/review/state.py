"""Pipeline state in the GRI database: asset_states (current stage + gates) and asset_events (every
transition, append-only). Visibility on the website is never changed here: only the publication
service (website /api/models/publish) flips robot_models / model_assets to published."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from ..sources.gri_db import rest, upsert

ROOT = Path(__file__).resolve().parents[2]


def now() -> str:
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def version(key: str) -> str:
    """GLB + viewer metadata; GPL also binds source metadata and retained notices."""
    from ..publish import db_meta
    d = ROOT / 'robots' / key
    m = json.loads((d / 'manifest.json').read_text())
    h = hashlib.sha256((d / 'model.glb').read_bytes())
    h.update(json.dumps(db_meta(m), sort_keys=True).encode())
    if m.get('provenance', {}).get('origin') == 'photo-illustration':
        h.update(json.dumps([m.get('source'), m.get('source_url'), m.get('license'),
                             m.get('photo_source'), m.get('license_info')], sort_keys=True).encode())
    if (m.get('license_info') or {}).get('spdx') == 'GPL-3.0':
        # Scope this addition to GPL: active permissive reviews keep their versions.
        h.update(json.dumps({'corresponding_source': m.get('corresponding_source'),
                             'license_info': m['license_info']}, sort_keys=True).encode())
        if (d / 'LICENSE').exists():
            h.update((d / 'LICENSE').read_bytes())
    return h.hexdigest()[:12]


def get(key: str) -> dict | None:
    rows = rest('GET', f'asset_states?select=*&key=eq.{key}')
    return rows[0] if rows else None


def transition(key: str, kind: str, robot_id: str | None, to: str, *, version: str | None, gates: dict | None = None,
               actor: str = 'pipeline', actor_kind: str = 'pipeline', reason: str | None = None,
               evidence: dict | None = None, attempts: int | None = None) -> dict:
    cur = get(key)
    frm = cur['stage'] if cur else None
    row = {'key': key, 'kind': kind, 'robot_id': robot_id, 'stage': to, 'version': version,
           'gates': gates if gates is not None else (cur or {}).get('gates', {}), 'reason': reason, 'updated_at': now()}
    if attempts is not None:
        row['attempts'] = attempts
    upsert('asset_states', [row], 'key')
    prev = cur or {}
    if frm != to or prev.get('version') != version or (gates is not None and gates != prev.get('gates')):
        rest('POST', 'asset_events', [{'key': key, 'kind': kind, 'robot_id': robot_id, 'from_stage': frm, 'to_stage': to,
                                       'version': version, 'actor': actor, 'actor_kind': actor_kind, 'gates': gates,
                                       'evidence': evidence, 'reason': reason}])
    return row
