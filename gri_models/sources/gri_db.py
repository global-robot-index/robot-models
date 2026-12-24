"""Read/write access to the GRI database.

On GRI's own machine this uses the pipeline helpers next to the repository
(../pipeline/gri_common.py). Elsewhere it reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from the
environment. Without either, building packages still works: only the GRI-specific steps (height
check against the GRI listing, review packets, publication) need the database.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pipeline'))
try:
    from gri_common import KEY, URL, rest, rest_all, upsert  # noqa: E402,F401
except Exception:  # not GRI's machine
    URL, KEY = os.environ.get('SUPABASE_URL', ''), os.environ.get('SUPABASE_SERVICE_ROLE_KEY', '')

    def rest(method, path, body=None, prefer='return=representation'):
        if not (URL and KEY):
            raise RuntimeError('GRI database not configured (set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY)')
        req = urllib.request.Request(f'{URL}/rest/v1/{path}', method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={'apikey': KEY, 'Authorization': f'Bearer {KEY}',
                                              'Content-Type': 'application/json', 'Prefer': prefer})
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = r.read()
            return json.loads(txt) if txt else None

    def rest_all(path):
        out, off = [], 0
        while True:
            page = rest('GET', f'{path}&limit=1000&offset={off}', prefer='') or []
            out += page
            if len(page) < 1000:
                return out
            off += 1000

    def upsert(table, rows, on):
        return rest('POST', f'{table}?on_conflict={on}', rows, prefer='resolution=merge-duplicates,return=representation')


def robots() -> list[dict]:
    comp = {c['id']: c for c in rest_all('companies?select=id,name_en,short_name,status')}
    rows = rest_all('robots?select=id,slug,name_en,model_family,category_slug,status,company_id&status=neq.archived')
    for r in rows:
        c = comp.get(r['company_id'], {})
        r['company'], r['company_short'] = c.get('name_en', ''), c.get('short_name', '')
    return rows


def robot_by_slug(slug: str) -> dict | None:
    rows = rest('GET', f'robots?select=id,slug,name_en,category_slug,status&slug=eq.{slug}')
    return rows[0] if rows else None


def height_spec(robot_id: str) -> float | None:
    """Height in metres from the GRI specs, used to sanity-check model scale."""
    from .figures import figures
    v = (figures([robot_id]).get(robot_id, {}).get('height_cm') or {}).get('num')
    return float(v) / 100 if v else None
