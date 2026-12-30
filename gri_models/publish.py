"""Helpers shared by the publication pipeline: the website metadata slice of a manifest, the
deterministic package gate and storage upload. Publishing itself is done by
gri_models.review.run decide --publish (independent reviews + gates A-H + website service).

Gates (nothing bypasses them):
  - every blocking check passed (verification.status == 'auto-checked')
  - licence status 'allowed' or 'share-alike'
  - fidelity 1-2 (AI / reconstructed) never carry internals
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

from .sources.gri_db import KEY, URL, rest, upsert

ROOT = Path(__file__).resolve().parents[1]


def db_meta(m: dict) -> dict:
    """The slice of the manifest the website reads (src/components/site/model3d.ts)."""
    v = m['verification']
    return {
        'schema': m['schema'], 'height_m': m['height_m'], 'size_m': m['size_m'],
        'bodies': [{k: b[k] for k in ('node', 'part', 'ex', 'c')} for b in m['bodies']],
        'parts': m['parts'],
        'joints': [{**{k: j[k] for k in ('name', 'type', 'origin', 'axis', 'limit', 'depth', 'moves')},
                    **({'mimic': j['mimic']} if j.get('mimic') else {})} for j in m['joints']],
        'fidelity': m['fidelity']['level'], 'modes': m['modes'], 'variant': m.get('variant', ''),
        'origin': m['provenance']['origin'], 'commit': m['provenance']['commit'],
        'checks': {'status': v['status'], 'failed': [c['id'] for c in v['checks'] if not c['ok']]},
        'reviewed': bool(v.get('reviewed_by')),
        # documented robot_options keys this geometry shows (configurator matching); never creates an option
        'options': m.get('options', []),
    } | ({'limitations': m['limitations']} if m.get('limitations') else {}) \
      | ({'ai': m['provenance'].get('ai'), 'credit': m.get('credit'), 'unitless': True}
         if m['provenance']['origin'] == 'photo-illustration' else {}) \
      | ({'not_shown': m['not_shown']} if m.get('not_shown') else {})


def gate(m: dict) -> str | None:
    if m['verification']['status'] != 'auto-checked':
        return 'blocking check failed: ' + ', '.join(c['id'] for c in m['verification']['checks'] if not c['ok'] and c['level'] == 'block')
    if m['license_info']['status'] not in ('allowed', 'share-alike'):
        return f"licence {m['license_info']['spdx']} is {m['license_info']['status']}"
    from .copyleft import source_error
    if problem := source_error(m, remote=True):
        return problem
    if m['fidelity']['level'] <= 2 and 'internals' in m['modes']:
        return 'reconstructed model cannot show internals'
    return None


def upload(path: str, data: bytes, ctype: str) -> str:
    req = urllib.request.Request(f'{URL}/storage/v1/object/media/{path}', data=data, method='POST',
                                 headers={'Authorization': f'Bearer {KEY}', 'apikey': KEY, 'Content-Type': ctype,
                                          'x-upsert': 'true', 'Cache-Control': 'max-age=31536000'})
    urllib.request.urlopen(req, timeout=120).read()
    return f'{URL}/storage/v1/object/public/media/{path}?v={int(time.time())}'


def main(argv):
    print('Direct upload is retired: it could overwrite a live model with an unreviewed version.\n'
          'Use the independent review pipeline instead:\n'
          '  python -m gri_models.review.run packets|visual|evidence|decide [--publish]')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
