"""Maker-table motor rings: stator/bore diameters and axial depths, live text, hash."""
import math

import numpy as np

from gri_models import maker_cad as mc

M = {'slug': 'test', 'access': {'sha256': 'xyz'}}
SPEC = {'measure': 'motor_rings', 'spec': 'diameter_mm',
        'text': '25 to 115 mm (stator, depending on version)',
        'bore_text': '11.6 to 68 mm (rotor inner diameter, depending on version)',
        'sha256': 'xyz', 'how': 'maker table', 'rings_mm': [69, 18.9, 42, 21, 29]}
LIVE = {'diameter_mm': SPEC['text'], 'hollow_shaft_mm': SPEC['bore_text']}
CABLE = (22, 19, 78)  # isolated protruding lead end, mm

# (diameter, z1, z2) mm: stator 69 (4 -> 22.9, depth 18.9), bore 42 (3.2 -> 23.6),
# rotor 42.6 with 0.3 mm chamfer (2.9 -> 23.9, depth 21), windings 66 and 49.8 (0 -> 29)
BASE = [(69, 4, 22.9), (42, 3.2, 23.6), (42.6, 2.9, 23.9), (66, 0, 29), (49.8, 0, 29)]


def live_text(overrides=None):
    texts = dict(LIVE, **(overrides or {}))

    def look(slug, field):
        assert slug == 'test', slug
        assert field in texts, f'unexpected live text lookup {field!r}'
        return texts[field]

    return look


def verts(rings=BASE, shift=(0, 0, 0), cable=CABLE, n=96):
    """Stacked n-point circles in XY about the common axis, at the given Z values, metres."""
    pts = []
    for d, z1, z2 in rings:
        for z in (z1, z2):
            for i in range(n):
                a = 2 * math.pi * i / n
                pts.append((d / 2000 * math.cos(a) + shift[0] / 1000,
                            d / 2000 * math.sin(a) + shift[1] / 1000,
                            z / 1000 + shift[2] / 1000))
    if cable:
        pts.append(tuple(c / 1000 + s / 1000 for c, s in zip(cable, shift)))
    return np.array(pts, float)


def test_exact_rings_with_protruding_lead_accepted():
    ok, detail = mc.size_check(M, SPEC, live_text=live_text(), verts=verts())
    assert ok, detail
    assert detail


def test_rigid_translation_accepted():
    ok, detail = mc.size_check(M, SPEC, live_text=live_text(), verts=verts(shift=(7, -4, 12)))
    assert ok, detail


def test_wrong_stator_diameter_rejected():  # 75 mm is still inside the 25 to 115 mm family range
    ok, detail = mc.size_check(M, SPEC, live_text=live_text(), verts=verts(rings=[(75, 4, 22.9)] + BASE[1:]))
    assert not ok, detail


def test_wrong_bore_rejected():  # 48 mm is still inside the 11.6 to 68 mm family range
    rings = [BASE[0], (48, 3.2, 23.6), (48.6, 2.9, 23.9)] + BASE[3:]
    ok, detail = mc.size_check(M, SPEC, live_text=live_text(), verts=verts(rings=rings))
    assert not ok, detail


def test_wrong_axial_depth_rejected():  # stator spans 20.9 mm instead of 18.9, diameters unchanged
    ok, detail = mc.size_check(M, SPEC, live_text=live_text(), verts=verts(rings=[(69, 4, 24.9)] + BASE[1:]))
    assert not ok, detail


def test_stale_live_bore_text_rejected():
    lt = live_text({'hollow_shaft_mm': '11.6 to 68 mm (rotor bore, depending on version)'})
    ok, detail = mc.size_check(M, SPEC, live_text=lt, verts=verts())
    assert not ok, detail


def test_hash_mismatch_rejected():
    m = {'slug': 'test', 'access': {'sha256': 'nope'}}
    ok, detail = mc.size_check(m, SPEC, live_text=live_text(), verts=verts())
    assert not ok, detail
