"""Automatic checks on a built package. A package can be published only when every 'block' check passes."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from .export import glb_nodes

MAX_BYTES = 2_500_000
# categories whose GRI 'height_cm' spec is the overall model height
HEIGHT_CATS = {'humanoid', 'quadruped', 'mobile-manipulator'}
# exact categories treated as small components: scale is checked on the
# bounding-box extents (size_m), not on overall height.
COMPONENT_CATS = {'other-component', 'lidar', 'actuator', 'reducer'}


def plausible_scale_ok(m: dict) -> tuple[bool, str]:
    """Return (ok, detail) for the plausible-scale check.

    Normal robot categories use the overall height: 0.03 < height_m < 4.0 m.
    Exact component categories (other-component, lidar, actuator, reducer)
    are small parts, so require every size_m finite and > 0 and
    0.005 < max(size_m) < 2.0 m.
    """
    if m['category'] in COMPONENT_CATS:
        s = np.asarray(m['size_m'], dtype=float)
        if not bool(np.all(np.isfinite(s))) or not bool(np.all(s > 0)):
            return False, f'size_m={list(map(float, s))} must be finite and > 0'
        mx = float(np.max(s))
        ok = 0.005 < mx < 2.0
        return ok, f'max extent {mx:.3f} m (need 0.005 < max < 2.0)'
    h = float(m['height_m'])
    if m.get('access') and m['category'] == 'dexterous-hand':   # small grippers lie flat; size-vs-maker checks their real size
        mx = float(np.max(np.asarray(m['size_m'], dtype=float)))
        return 0.03 < mx < 4.0, f'longest side {mx:.3f} m (need 0.03 < longest side < 4.0)'
    ok = 0.03 < h < 4.0
    return ok, f'{h} m (need 0.03 < height < 4.0)'


def run(m: dict, glb: Path, opts: dict, gri_height_m: float | None = None) -> dict:
    checks = []
    def add(cid, ok, detail='', level='block'):
        checks.append({'id': cid, 'ok': bool(ok), 'level': level, 'detail': detail})

    nodes = {b['node'] for b in m['bodies']}
    in_glb = glb_nodes(glb)
    add('component-boundaries', nodes == in_glb, f'{len(in_glb)} nodes in GLB, {len(nodes)} in manifest')
    add('parts', all(b['part'] for b in m['bodies']) and len(m['parts']) >= 1, f"{len(m['parts'])} parts")
    add('explode-finite', all(np.isfinite(b['ex']).all() for b in m['bodies']))
    lo = np.array([-m['size_m'][0], -0.1, -m['size_m'][1]]) * 0.6 - 0.05
    hi = np.array([m['size_m'][0], m['size_m'][2] * 1.7, m['size_m'][1]]) * 0.6 + 0.05
    bad = [j['name'] for j in m['joints'] if not (np.all(np.array(j['origin']) >= lo) and np.all(np.array(j['origin']) <= hi))]
    add('joint-pivots-inside', not bad, ', '.join(bad[:5]), level='warn')
    add('size', m['bytes'] <= MAX_BYTES, f"{m['bytes'] // 1024} KB")
    add('licence', m['license_info']['status'] in ('allowed', 'share-alike', 'maker-cad'),
        f"{m['license_info']['spdx']} -> {m['license_info']['status']}")
    notes = m['provenance'].get('import_notes') or []
    add('meshes-complete', not any(n.startswith(('missing', 'unreadable')) for n in notes), '; '.join(notes[:3]))
    ok, detail = plausible_scale_ok(m)
    add('plausible-scale', ok, detail)
    if gri_height_m and m['category'] in HEIGHT_CATS:
        h = m['height_m']
        r = h / gri_height_m
        add('height-vs-spec', 0.75 < r < 1.3, f'model {h} m vs GRI spec {gri_height_m} m', level='warn')
    if m.get('access'):  # class "built from the maker's public CAD file": a maker figure must confirm the size
        from ..maker_cad import size_check
        ok, detail = size_check(m, opts.get('size_check'), verts=opts.get('_verts'), zero=opts.get('_zero_joints'),
                                points=opts.get('_points'), workspace=opts.get('_workspace'))
        add('size-vs-maker', ok, detail)
    status = 'auto-checked' if all(c['ok'] for c in checks if c['level'] == 'block') else 'failed'
    return {'status': status, 'checks': checks, 'reviewed_by': None, 'reviewed_at': None}
