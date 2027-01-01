"""STEP importer: names, units, colours, and what is removed (fasteners, envelopes, enclosed parts)."""
import numpy as np
import pytest
import trimesh

from gri_models.importers import step


def box(size, at=(0, 0, 0), rgba=None):
    m = trimesh.creation.box(size)
    m.apply_translation(at)
    if rgba is not None:
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=rgba))
    return m


def fake_tessellate(parts, tmp_path):
    sc = trimesh.Scene()
    for name, m in parts.items():
        sc.add_geometry(m, node_name=name, geom_name=name)
    out = tmp_path / 'fake.glb'
    out.write_bytes(trimesh.exchange.gltf.export_glb(sc))
    return lambda *a, **k: out


def load(monkeypatch, tmp_path, parts, **kw):
    monkeypatch.setattr(step, 'tessellate', fake_tessellate(parts, tmp_path))
    f = tmp_path / 'x.step'
    f.write_text('x')
    return step.load(f, **kw)


ROBOT = {
    'Base': box((0.4, 0.4, 0.2), (0, 0, 0.1), [200, 30, 30, 255]),
    'Link 1': box((0.15, 0.15, 0.5), (0, 0, 0.45)),
    'Link 2': box((0.12, 0.12, 0.4), (0, 0, 0.9)),
}


def test_parts_names_and_colours(monkeypatch, tmp_path):
    ir = load(monkeypatch, tmp_path, ROBOT, colours={'^Link': [0.1, 0.1, 0.1, 1.0]})
    by = {b.name: b for b in ir.bodies}
    assert set(by) == {'Base', 'Link 1', 'Link 2'} and not ir.joints and ir.source_format == 'step'
    assert np.allclose(by['Base'].pieces[0].rgba[:3], [200 / 255, 30 / 255, 30 / 255], atol=0.01)
    assert np.allclose(by['Link 1'].pieces[0].rgba, [0.1, 0.1, 0.1, 1.0])


def test_unit_scale(monkeypatch, tmp_path):
    ir = load(monkeypatch, tmp_path, ROBOT, unit_scale=0.001)
    v = np.concatenate([p.v for b in ir.bodies for p in b.pieces])
    assert np.ptp(v[:, 2]) == pytest.approx(1.1 * 0.001, rel=1e-3)


@pytest.mark.parametrize('up', ['y', 'z'])
def test_joint_limited_workspace(monkeypatch, tmp_path, up):
    from gri_models.maker_cad import size_check
    from gri_models.processing.normalize import normalize
    volume = trimesh.creation.cylinder(radius=1.5, height=2, sections=128)
    if up == 'y':
        volume.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    rule = {'match': '^Sweep$', 'why': 'operating diagram', 'workspace': True}
    spec = {'spec': 'reach_mm', 'figure_mm': 1500, 'measure': 'cad_workspace',
            'sha256': 'test', 'how': 'Full wrist locus in drawing'}

    def check(solid, scale=1, sha='test', live=1500):
        ir = load(monkeypatch, tmp_path, {**ROBOT, 'Sweep': solid}, drop=[rule], keep='.', up=up)
        assert all(b.name != 'Sweep' for b in ir.bodies)
        w, h, d = normalize(ir, scale=scale)['size']
        m = {'slug': 'arm', 'size_m': [w, d, h], 'access': {'sha256': sha}}
        return size_check(m, spec, live=lambda *_: live, workspace=ir.workspace)[0]

    assert check(volume)
    assert not check(volume, live=None)
    assert not check(volume, sha='another-file')
    assert not check(volume, scale=.95)
    assert not check(volume.copy().apply_translation([.012, 0, 0]))
    assert not check(box((3, 3, 3)))  # four extremes match, radial distance does not
    # A drawing can use a displaced assembly datum. It must agree with the
    # declared shaft centre, not an origin fitted to whatever solid was found.
    rule['workspace_origin_mm'] = [12, -50]
    assert not check(volume)
    shifted = volume.copy().apply_translation([.012, 0, -.050] if up == 'y' else [.012, -.050, 0])
    assert check(shifted)
    assert not check(shifted.copy().apply_scale(.99))
    rule['workspace_origin_mm'] = [np.nan, 0]
    with pytest.raises(ValueError, match='two finite coordinates'):
        check(shifted)


def test_ceiling_scara_uses_the_mount_but_checks_entire_machine(monkeypatch, tmp_path):
    from gri_models.maker_cad import size_check

    # Reach 300 mm; the motor above the mounting face makes the assembly 750 mm tall.
    parts = {'Mount': box((.16, .15, .05), (0, 0, -.025)),
             'Motor': box((.11, .10, .25), (0, 0, .125)),
             'Housing': box((.38, .10, .2), (.14, 0, -.32)),
             'Spindle': box((.03, .03, .26), (.30, 0, -.37)),
             'Sweep': trimesh.creation.cylinder(radius=.3, height=.12, sections=128)}
    rule = dict(match='^Sweep$', why='travel', workspace=True,
                ceiling_scara=dict(mount='Mount', forearm='Housing', spindle='Spindle'))
    ir = load(monkeypatch, tmp_path, parts, drop=[rule], keep='.', up='z')
    spec = dict(measure='ceiling_scara', spec='reach_mm', figure_mm=300, dims_mm=[150, 150],
                plan_mm=[410, 150], housing_mm=200, projection_mm=80, stroke_mm=120,
                sha256='test', how='side and mounting drawings')

    def check(height=.75, mounting='ceiling', **changes):
        model = dict(slug='arm', size_m=[.15, .41, height], access={'sha256': 'test'})
        return size_check(model, spec | changes, workspace=ir.workspace,
                          live=lambda _, field: {'reach_mm': 300, 'dof': 4}[field],
                          live_text=lambda _, field: {'arm_type': 'SCARA', 'mounting': mounting}[field])[0]

    assert check()
    assert not check(height=.5)  # Dropping the upper drive must still fail.
    assert not check(mounting='floor')
    assert not check(stroke_mm=115)
    assert not check(projection_mm=81)
    assert not check(housing_mm=199)
    assert not check(plan_mm=[405, 150])
    assert not check(dims_mm=[150, 151])
    assert not check(measure='cad_workspace')  # Standard standing-arm guard still applies.


def test_level_tilted_assembly(monkeypatch, tmp_path):
    sc = trimesh.Scene()
    tilt = trimesh.transformations.rotation_matrix(np.deg2rad(11), [1, 0, 0])
    for name, m in ROBOT.items():
        # Keep placement in the scene graph, separate from local mesh geometry.
        world = tilt @ trimesh.transformations.translation_matrix(m.centroid)
        sc.add_geometry(m.copy().apply_translation(-m.centroid), node_name=name, transform=world)
    glb = tmp_path / 'tilted.glb'
    glb.write_bytes(trimesh.exchange.gltf.export_glb(sc))
    monkeypatch.setattr(step, 'tessellate', lambda *args: glb)
    f = tmp_path / 'tilted.step'
    f.write_text('x')
    ir = step.load(f, rotate_x_deg=-11)
    assert len(ir.bodies) == len(ROBOT)
    for body in ir.bodies:
        assert np.allclose(body.pieces[0].v, ROBOT[body.name].vertices, atol=1e-7)
        assert np.allclose(body.origin, ROBOT[body.name].centroid)
    with pytest.raises(ValueError, match='finite'):
        step.load(f, rotate_x_deg=np.nan)


def test_material_split_solid_keeps_every_triangle(monkeypatch, tmp_path):
    cube = box((1, 1, 1))
    caps = np.abs(cube.face_normals[:, 2]) == 1
    parts = {name: trimesh.Trimesh(cube.vertices, cube.faces[mask], process=False)
             for name, mask in [('ends', caps), ('walls', ~caps)]}
    ir = load(monkeypatch, tmp_path, parts, join_shell_colour=[0.5, 0.5, 0.5, 1])
    assert len(ir.bodies) == 1
    piece = ir.bodies[0].pieces[0]
    solid = trimesh.Trimesh(piece.v, piece.f)
    assert len(solid.faces) == 12 and solid.is_volume and solid.volume == pytest.approx(1)
    with pytest.raises(ValueError, match='no complementary'):
        load(monkeypatch, tmp_path, {'ends': parts['ends'], 'copy': parts['ends']},
             join_shell_colour=[0.5, 0.5, 0.5, 1])


def test_fasteners_and_envelopes_removed_by_name(monkeypatch, tmp_path):
    parts = {**ROBOT, 'Screw M4x10': box((0.01, 0.01, 0.02), (0.2, 0, 0.1)), 'DIN912 bolt': box((0.01, 0.01, 0.02), (-0.2, 0, 0.1)),
             'Work Envelope': box((2, 2, 2), (0, 0, 1))}
    ir = load(monkeypatch, tmp_path, parts)
    assert {b.name for b in ir.bodies} == {'Base', 'Link 1', 'Link 2'}
    assert any('fastener' in n for n in ir.notes) and any('envelope' in n for n in ir.notes)


def test_oversized_unnamed_body_is_an_envelope(monkeypatch, tmp_path):
    ir = load(monkeypatch, tmp_path, {**ROBOT, 'NAUO10': box((3, 3, 3), (0, 0, 1))})
    assert 'NAUO10' not in {b.name for b in ir.bodies}
    assert any('oversized' in n for n in ir.notes)


def test_enclosed_part_is_removed_and_keep_protects(monkeypatch, tmp_path):
    parts = {'Shell': trimesh.creation.box((0.4, 0.4, 0.4)), 'Motor': box((0.1, 0.1, 0.1)), 'Arm': box((0.1, 0.1, 0.6), (0, 0, 0.5))}
    ir = load(monkeypatch, tmp_path, parts, envelope_ratio=99)
    assert 'Motor' not in {b.name for b in ir.bodies} and any('enclosed' in n for n in ir.notes)
    ir = load(monkeypatch, tmp_path, parts, envelope_ratio=99, keep='Motor')
    assert 'Motor' in {b.name for b in ir.bodies}


def test_drop_rule_must_match(monkeypatch, tmp_path):
    ir = load(monkeypatch, tmp_path, {**ROBOT, 'Cable guide': box((0.02, 0.02, 0.2), (0.3, 0, 0.5))},
              drop=[{'match': 'cable', 'why': 'cable, not hardware'}])
    assert 'Cable guide' not in {b.name for b in ir.bodies} and any('cable, not hardware' in n for n in ir.notes)
    with pytest.raises(ValueError):
        load(monkeypatch, tmp_path, ROBOT, drop=[{'match': 'nothing-like-this', 'why': 'x'}])


def test_gbk_mojibake_names_are_repaired():
    assert step.fix_name('底座'.encode('gbk').decode('latin-1')) == '底座'
    assert step.fix_name('Base') == 'Base'


def test_zip_member_is_extracted(tmp_path, monkeypatch):
    import zipfile
    monkeypatch.setattr(step, 'CACHE', tmp_path / 'cache')
    z = tmp_path / 'a.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('doc/readme.txt', 'x')
        f.writestr('cad/small.step', 'a')
        f.writestr('cad/big.step', 'bbbb')
    assert step.extract(z).read_text() == 'bbbb'
    assert step.extract(z, 'small.step').read_text() == 'a'
    with pytest.raises(FileNotFoundError):
        step.extract(z, 'missing.step')
