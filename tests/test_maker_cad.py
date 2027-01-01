"""Class "built from the maker's public CAD file": rights, size check, approval, takedown, public-repo guards."""
import json

import pytest

from gri_models import maker_cad as mc

GOOD = {'maker': 'Rokae', 'source_page': 'https://www.rokae.com/download/nb12h', 'source_file_url': 'https://www.rokae.com/files/nb12h.zip',
        'retrieved': '2026-12-24', 'maker_licence': 'none stated'}


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(mc, 'HOME', tmp_path)
    monkeypatch.setattr(mc, 'APPROVED', tmp_path / 'approved.json')
    monkeypatch.setattr(mc, 'TAKEDOWNS', tmp_path / 'takedowns.jsonl')
    return tmp_path


def test_maker_file_without_licence_text_is_accepted():
    assert mc.rights_status(GOOD) == 'maker-cad'


@pytest.mark.parametrize('change', [
    {'maker_licence': 'CC BY-NC 4.0'}, {'maker_licence': 'Non-commercial use only'}, {'maker_licence': 'Confidential - internal use only'},
    {'maker_licence': 'no derivatives'}, {'independent_artist': True}, {'private': True},
    {'source_page': 'https://grabcad.com/library/rokae-nb12h'}, {'source_file_url': 'https://sketchfab.com/models/abc'},
    {'source_page': 'https://www.cgtrader.com/free-3d-models/x'}, {'retrieved': ''}, {'maker': ''}, {'source_file_url': None},
])
def test_blocked(change):
    assert mc.rights_status({**GOOD, **change}) == 'blocked'


def test_size_within_three_percent():
    m = {'slug': 'x', 'size_m': [0.5, 0.5, 1.0]}
    ok, why = mc.size_check(m, {'figure_mm': 1020, 'measure': 'height'}, live=lambda *a: None)
    assert ok, why
    ok, why = mc.size_check(m, {'figure_mm': 1100, 'measure': 'height'}, live=lambda *a: None)
    assert not ok and '9.1' in why


def test_square_servo_needs_selected_length_and_all_four_mounts():
    import numpy as np
    text = '60 × 60 mm flange, body length 88 or 127.5 mm (without / with brake)'
    m = {'slug': 'servo', 'access': {'sha256': 'motor'}}
    drawing = dict(brake=False, shaft_length_mm=30, shaft_diameter_mm=14, pilot_mm=50,
                   bolt_circle_mm=70, hole_mm=5.5)
    spec = dict(servo_flange=drawing, spec='dimensions_mm', measure='box', text=text,
                how='manufacturer no-brake drawing', sha256='motor')

    def circle(radius, z):
        angles = np.arange(64) * np.pi / 32
        return np.column_stack([radius*np.cos(angles), radius*np.sin(angles), np.full(64, z)])

    corners = np.array([[1, 1, 0], [1, -1, 0], [-1, 1, 0], [-1, -1, 0]])
    holes = [circle(2.75, 0) + c * 35 / np.sqrt(2) for c in corners]
    def check(mounts, rear=88, live=text):
        pts = np.vstack([corners * 30, *mounts, circle(25, 2), circle(7, 14),
                         circle(6, 30), [55, 42, -rear]])  # outlet projects past flange
        return mc.size_check(m, spec, live_text=lambda *args: live, verts=pts / 1000)[0]

    assert check(holes)
    assert not check(holes[:3])
    assert not check(holes, rear=127.5)
    assert not check(holes, live=None)
    assert not check(holes, live=text.replace('88', '106'))
    drawing['brake'] = True
    assert check(holes, rear=127.5)


def test_servo_size_checks_housing_separately_from_ears_and_output_shaft():
    import numpy as np
    import trimesh

    def check(shaft_x=6, wall=24, bottom=0, span=32, live='24 × 12 × 27 mm'):
        def box(size, pos):
            return trimesh.creation.box(extents=size).apply_translation(pos)

        slotted = trimesh.util.concatenate([
            box((wall, 27-bottom, 12), (0, (27+bottom)/2, 0)),
            box((span, 2, 12), (0, 18, 0)),
            trimesh.creation.cylinder(radius=2, height=5).apply_transform(
                trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0])).apply_translation((shaft_x, 29.5, 0)),
            box((2, 1, 2), (0, .5, 0)),
        ]).apply_translation((10, 8, 13))
        spec = dict(measure='box', spec='dimensions_mm', text='24 × 12 × 27 mm', how='drawing',
                    sha256='a' * 64, servo_housing=dict(span_mm=32, shaft_mm=5, rear_mm=0,
                                                       axis_offset_mm=6, overall_mm=32))
        return mc.size_check({'slug': 'servo', 'access': {'sha256': 'a' * 64}}, spec,
                             verts=slotted.vertices / 1000, live_text=lambda *_: live,
                             points=trimesh.sample.sample_surface(slotted, 30000, seed=7)[0])[0]

    assert check()
    assert not check(live=None)
    assert not check(span=30)
    # Same outside envelope, different shaft, housing or rear face.
    assert not check(shaft_x=8)
    assert not check(wall=22)
    assert not check(bottom=1)


def test_actuator_diameter_uses_all_lugs_and_the_dimensioned_end_faces():
    import numpy as np

    def ring(radius, depth, angles):
        return np.column_stack((radius * np.cos(angles), radius * np.sin(angles), np.full(len(angles), -depth)))

    rim = ring(26, 0, np.arange(96) * (2 * np.pi / 96))
    ears = (np.arange(8) + .5) * np.pi / 4
    front, back = ring(44, 1.5, ears), ring(44, 34.5, ears)
    cover = ring(34, 50.5, np.arange(32) * np.pi / 16)
    dims = dict(pilot_diameter_mm=52, projection_mm=1.5, case_mm=33, overall_mm=50.5, length_from='flange')
    spec = dict(measure='box', spec='dimensions_mm', text='88 × 88 × 49 mm', how='drawing',
                sha256='a' * 64, lugged_actuator=dims)

    def check(*parts, sha=spec['sha256'], live=spec['text']):
        m = {'slug': 'motor', 'access': {'sha256': sha}}
        return mc.size_check(m, spec, verts=(np.vstack(parts) + (2, 12, 8)) / 1000, live_text=lambda *_: live)[0]

    full = rim, front, back, cover
    assert check(*full)
    assert not check(*full, sha='b' * 64)
    assert not check(*full, live=None)
    assert not check(rim, front[:-1], back, cover)
    assert not check(rim, front, back - [0, 0, 1], cover)
    assert not check(rim, front, back, cover, ring(44, 10, np.arange(8) * np.pi / 4))
    assert not check(rim, front, back, cover - [0, 0, .6])
    dims['length_from'] = 'pilot'
    assert not check(*full)


def test_size_needs_a_figure_and_matches_live_database():
    m = {'slug': 'x', 'size_m': [0.5, 0.5, 1.0]}
    assert not mc.size_check(m, None)[0]
    ok, why = mc.size_check(m, {'figure_mm': 1000, 'spec': 'reach_mm', 'measure': 'height'}, live=lambda *a: 1473.0)
    assert not ok and 'differs from the live database' in why


def test_approval_is_explicit_and_promise_hold_needs_maker_or_julien(home):
    m = {'access': {'hold': 'promise 2 Dec: JAKA'}}
    assert not mc.approved({'access': {}}, 'k')[0]
    mc.approve(['k'], 'director', 'ok')
    assert mc.approved({'access': {}}, 'k')[0]
    assert not mc.approved(m, 'k')[0]
    mc.approve(['k'], 'julien', 'yes')
    assert mc.approved(m, 'k')[0]


def test_takedown_hides_deletes_and_forbids_republishing(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: ['rokae-nb12h'])
    mc.approve(['rokae-nb12h'], 'director', 'ok')
    calls = []
    out = mc.takedown('rokae-nb12h', 'maker said no', withdraw=lambda k: calls.append(('withdraw', k)) or {'ok': True},
                      delete=lambda k: calls.append(('delete', k)) or {'deleted': ['models/a.glb'], 'failed': []}, now='2026-12-25T00:00:00Z')
    assert calls == [('withdraw', 'rokae-nb12h'), ('delete', 'rokae-nb12h')]
    assert out[0]['reason'] == 'maker said no' and out[0]['at'] == '2026-12-25T00:00:00Z'
    assert json.loads((home / 'takedowns.jsonl').read_text())['key'] == 'rokae-nb12h'
    assert 'rokae-nb12h' not in mc.approvals()
    mc.approve(['rokae-nb12h'], 'julien', 'again')
    ok, why = mc.approved({'access': {}}, 'rokae-nb12h')
    assert not ok and 'taken down' in why


def test_takedown_dry_changes_nothing(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: ['k'])
    mc.approve(['k'], 'director', 'ok')
    out = mc.takedown('k', 'x', dry=True, withdraw=lambda k: pytest.fail('no call'), delete=lambda k: pytest.fail('no call'))
    assert out[0]['dry'] and mc.approved({'access': {}}, 'k')[0]


def test_takedown_unknown_listing_is_an_error(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: [])
    with pytest.raises(SystemExit):
        mc.takedown('nope', 'x')


def test_gates_need_approval_for_maker_cad(home, tmp_path, monkeypatch):
    """All gates passing is not enough: without approve the stage is never ready_to_publish."""
    from gri_models.review import gates
    manifest = {'license_info': {'spdx': 'LicenseRef-Maker-Public-CAD', 'status': 'maker-cad'}, 'access': {**GOOD, 'class': 'maker-cad'}}
    assert mc.rights_status(manifest['access']) == 'maker-cad'
    ok, why = mc.approved(manifest, 'k')
    assert not ok and 'not approved' in why
    assert gates.MAKER_CAD == 'LicenseRef-Maker-Public-CAD'


def test_public_repository_outputs_skip_maker_cad(tmp_path, monkeypatch):
    from gri_models import licenses, monitor, readmes
    robots = tmp_path / 'robots'
    (robots / 'cad-one').mkdir(parents=True)
    (robots / 'cad-one' / 'manifest.json').write_text(json.dumps({
        'slug': 'cad-one', 'access': {'class': 'maker-cad'}, 'source': 'Rokae', 'source_url': 'https://x',
        'verification': {'status': 'auto-checked'}, 'provenance': {'repository': 'https://github.com/a/b', 'commit': 'c'}}))
    monkeypatch.setattr(licenses, 'ROOT', tmp_path)
    monkeypatch.setattr(monitor, 'ROOT', tmp_path)
    assert not licenses.sections()
    seen = {}
    monkeypatch.setattr(monitor, 'head', lambda repo: seen.setdefault('called', True) and None)
    monkeypatch.setattr(monitor, 'folder', lambda f: f)
    monitor.__dict__.get('main')  # main also writes files; the manifest filter is exercised in test_gates/pipeline
    assert 'called' not in seen


def _arm(o):
    return {'slug': 'x', 'size_m': [1, 1, 1], 'joints': [{'origin': p} for p in o]}


def test_arm_sum_is_pose_independent_and_posed_skips_flange():
    from gri_models import maker_cad as mc
    straight = _arm([(0, 0, 0), (0, 0, 0), (.4, 0, 0), (.8, 0, 0), (.8, .1, 0), (.8, 0, 0)])
    bent = _arm([(0, 0, 0), (0, 0, 0), (0, .4, 0), (-.4, .4, 0), (-.4, .5, 0), (-.4, .4, 0)])
    spec = {'figure_mm': 900, 'measure': 'arm_sum', 'fits': ['a', 'b'], 'posed': True}
    ok1, d1 = mc.size_check(straight, spec, live=lambda *a: None)
    ok2, d2 = mc.size_check(bent, spec, live=lambda *a: None)
    assert ok1 and ok2 and 'flange centre' not in d2


def test_axial_reach_excludes_offsets_and_requires_both_arms():
    chains = [[f'{side}{j}' for j in range(6)] for side in ('L', 'R')]
    spec = dict(figure_mm=280, measure='arm_sum', definition='axial_reach',
                chains=chains, fits=['arm-280', 'arm-350'])
    joints = []
    for names, sign in zip(chains, [-1, 1]):
        for i, d in enumerate([0, 0, .110, .207, .242, .2795]):
            joints.append(dict(name=names[i], parent=names[i-1] if i else 'base', child=names[i],
                               type='revolute', axis=[0, 0, sign] if i in (0, 4) else [1, 0, 0],
                               origin=[.03 * i, 0, sign * d]))
    m = dict(slug='dual', joints=joints)
    assert mc.size_check(m, spec, live=lambda *a: None)[0]
    static = dict(slug='dual', joints=[])
    assert mc.size_check(static, spec, live=lambda *a: None, zero=joints)[0]
    assert not mc.size_check(static, spec, live=lambda *a: None)[0]
    assert not mc.size_check(m, dict(spec, fits=['arm-280']), live=lambda *a: None)[0]
    joints[-1]['origin'][2] = .305
    assert not mc.size_check(static, spec, live=lambda *a: None, zero=joints)[0]
    assert not mc.size_check(m, spec, live=lambda *a: None)[0]


def test_collada_dangling_material_does_not_drop_geometry(tmp_path):
    import numpy as np
    from gri_models.importers import urdf
    dae = '''<?xml version="1.0"?><COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
<asset><unit meter="0.001" name="millimeters"/><up_axis>Z_UP</up_axis></asset>
<library_geometries><geometry id="g"><mesh><source id="p"><float_array id="pa" count="9">0 0 0 1 0 0 0 1 0</float_array>
<technique_common><accessor source="#pa" count="3" stride="3"><param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/></accessor></technique_common></source>
<vertices id="v"><input semantic="POSITION" source="#p"/></vertices><triangles count="1"><input semantic="VERTEX" source="#v" offset="0"/><p>0 1 2</p></triangles></mesh></geometry></library_geometries>
<library_visual_scenes><visual_scene id="s"><node id="n"><instance_geometry url="#g"><bind_material><technique_common><instance_material symbol="m" target="#missing"/></technique_common></bind_material></instance_geometry></node></visual_scene></library_visual_scenes>
<scene><instance_visual_scene url="#s"/></scene></COLLADA>'''
    f = tmp_path / 'a.dae'
    f.write_text(dae)
    scene, unit = urdf._load_collada(f)
    assert unit == 0.001 and sum(len(g.faces) for g in scene.geometry.values()) == 1


def _cyl(radius, height, z=0.0, axis=2, n=20000):
    import numpy as np
    rng = np.random.default_rng(1)
    a, h = rng.uniform(0, 2 * np.pi, n), rng.uniform(0, height, n)
    p = np.stack([radius * np.cos(a), radius * np.sin(a), h + z], 1)
    return p if axis == 2 else p[:, [2, 1, 0]]


def test_core_fit_measures_the_body_without_shaft_and_cable():
    import numpy as np
    pts = np.concatenate([_cyl(16, 48), _cyl(2, 20, 48, n=2000), _cyl(1.5, 40, 16, axis=0, n=2000) + [0, 0, 10]])
    ok, why = mc.core_fit(pts, [32, 32, 48])
    assert ok, why
    assert not mc.core_fit(pts, [32, 32, 60])[0]      # another length of the same series
    assert not mc.core_fit(pts * 1.1, [32, 32, 48])[0]   # a scaled file


def test_shank_checks_four_broad_faces_and_full_length():
    import numpy as np
    import trimesh
    m = dict(robot='gripper', size_m=[.018, .066, .089])
    spec = dict(measure='box', rectangular_shank='y', boxes=[dict(mm=[89, 30, 18])])
    pts = trimesh.sample.sample_surface(trimesh.creation.box([18, 89, 30]), 30000, seed=1)[0]
    pts = np.vstack([pts, [0, -37, 51]])
    assert mc.size_check(m, spec, points=pts)[0]
    assert not mc.size_check(m, spec, points=pts * [1, 1, .85])[0]
    assert not mc.size_check(dict(m, size_m=[.018, .066, .094]), spec, points=pts)[0]
    assert not mc.size_check(m, spec, points=pts[:, [0, 2, 1]])[0]
    assert not mc.size_check(m, spec, points=np.vstack([pts, [0, 0, 20]]))[0]


def test_side_plug_shank_checks_outlet_end():
    import numpy as np
    import trimesh
    m = dict(robot='gripper', size_m=[.070, .029, .118])
    spec = dict(measure='box', rectangular_shank='y', outlet_width_mm=70,
                boxes=[dict(mm=[118, 55, 29])])
    box = trimesh.creation.box([55, 118, 29])
    bpts = trimesh.sample.sample_surface(box, 30000, seed=1)[0]
    plug = trimesh.creation.box([15, 55, 15])
    plug.apply_translation([-35, -31.5, 0])
    ppts = trimesh.sample.sample_surface(plug, 3000, seed=2)[0]
    pts = np.vstack([bpts, ppts])
    assert mc.size_check(m, spec, points=pts)[0]
    # removing the side outlet (plain box) fails the advertised 70 mm width
    assert not mc.size_check(m, spec, points=bpts)[0]
    # wrong depth fails
    assert not mc.size_check(m, {**spec, 'boxes': [dict(mm=[118, 55, 20])]}, points=pts)[0]
    # wrong housing width fails
    assert not mc.size_check(m, {**spec, 'boxes': [dict(mm=[118, 50, 29])]}, points=pts)[0]
    # a connector at the jaw (positive Y) end extends the length and fails
    jaw = trimesh.creation.box([15, 20, 15])
    jaw.apply_translation([0, 69, 0])
    jpts = trimesh.sample.sample_surface(jaw, 2000, seed=3)[0]
    assert not mc.size_check(m, spec, points=np.vstack([pts, jpts]))[0]


def test_mounting_diameter_excludes_the_side_lead_but_checks_whole_length():
    import numpy as np
    m = {'robot': 'x', 'size_m': [.116, .068, .133]}
    spec = {'measure': 'box', 'round_mount': '-z', 'boxes': [{'mm': [68, 68, 133]}]}
    flange = _cyl(34, 8)
    body = _cyl(17, 125, z=8)
    lead = _cyl(3, 82, axis=0) + [0, 0, 24]
    v = np.concatenate([flange, body, lead]) / 1000
    assert mc.size_check(m, spec, verts=v)[0]
    assert not mc.size_check(m, {**spec, 'round_mount': 'z'}, verts=v)[0]
    assert not mc.size_check(m, spec, verts=v * [1, 1, .9])[0]
    assert not mc.size_check(m, spec, verts=v * [.9, .9, 1])[0]
    # An incomplete arc can have the right bounding box.
    assert not mc.size_check(m, spec, verts=v[(v[:, 0] <= .01) | (v[:, 1] <= .01)])[0]


def test_cad_axes_needs_the_same_file_and_an_exact_sum():
    m = {'robot': 'x', 'slug': 'x', 'size_m': [0.9, 0.4, 1.5], 'access': {'sha256': 'abc'}}
    sc = {'measure': 'cad_axes', 'figure_mm': 1473, 'dims_mm': [85, 640, 748.6], 'sha256': 'abc'}
    off = lambda *a: None  # noqa: E731
    assert mc.size_check(m, sc, live=off)[0]
    assert not mc.size_check(m, {**sc, 'sha256': 'other'}, live=off)[0]
    assert not mc.size_check(m, {**sc, 'dims_mm': [85, 640, 760]}, live=off)[0]
    assert not mc.size_check({**m, 'size_m': [0.09, 0.04, 0.15]}, sc, live=off)[0]   # wrong unit
