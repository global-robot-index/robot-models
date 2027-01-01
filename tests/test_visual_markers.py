"""Reviewed primitive markers may lose visuals, never their kinematic graph."""
from types import SimpleNamespace

import numpy as np
import pytest

from gri_models import build
from gri_models.importers import urdf, xacro
from gri_models.sources.resolve import Resolved


SPHERE = '<visual><geometry><sphere radius="0.002"/></geometry></visual>'
BOX = '<visual><geometry><box size="0.012 0.001 0.006"/></geometry></visual>'
RULE = dict(link='marker', why='Reviewed nonphysical policy target',
            shape='sphere', count=1, radius=0.002)


@pytest.fixture
def source(tmp_path):
    path = tmp_path / 'marker.urdf'
    path.write_text(
        f'<robot name="fixture"><link name="base"/><link name="marker">{SPHERE}</link>'
        f'<link name="child">{BOX}</link>'
        '<joint name="drive" type="revolute"><parent link="base"/><child link="marker"/>'
        '<origin xyz="0 0 1"/><axis xyz="0 0 1"/>'
        '<limit lower="-2" upper="2" effort="1" velocity="1"/></joint>'
        '<joint name="descendant" type="fixed"><parent link="marker"/><child link="child"/>'
        '<origin xyz="1 0 0"/></joint></robot>')
    return path


def test_data_submodule_resolves_nested_xacro_and_package_mesh(tmp_path, monkeypatch):
    import trimesh

    monkeypatch.setattr(build, 'ROOT', tmp_path / 'build')
    repo = tmp_path / 'robot-files'
    repo.mkdir()
    trimesh.creation.box([.3, .2, .1]).export(repo / 'part.stl')
    src = repo / 'main.xacro'
    src.write_text('<robot xmlns:xacro="http://ros.org/wiki/xacro" name="test">'
                   '<xacro:include filename="$(find vendor_description)/data/link.xacro"/></robot>')
    (repo / 'link.xacro').write_text(
        '<robot><link name="base"><visual><geometry>'
        '<mesh filename="package://vendor_description/data/part.stl"/>'
        '</geometry></visual></link></robot>')
    res = Resolved(src, 'xacro', '', repo, '', '', None, '')
    cfg = dict(xacro_mount='vendor_description/data')
    model = build.load_ir(res, cfg)
    assert len(model.bodies) == 1 and len(model.bodies[0].pieces) == 1
    assert res.packages is None and cfg['xacro_mount'] == 'vendor_description/data'
    with pytest.raises(ValueError, match='mount'):
        build.load_ir(res, dict(xacro_mount='vendor_description/../bad'))


def test_urdf_template_expands_only_on_request_and_review_uses_built_names(tmp_path, monkeypatch):
    from gri_models.review import evidence

    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(evidence, 'ROOT', tmp_path)
    path = tmp_path / 'agv.urdf'
    path.write_text('<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="agv">'
                    '<xacro:arg name="namespace" default=""/>'
                    '<xacro:property name="namespace" value="$(arg namespace)"/>'
                    '<link name="${namespace}chassis">' + BOX + '</link></robot>')
    src = 'file:' + str(path)
    res = build.resolve(src)
    assert build.load_ir(res, {}).bodies[0].name == '${namespace}chassis'
    opts = dict(expand_xacro=True, xacro_args={'namespace': 'demo_'}, _slug='example')
    assert build.load_ir(res, opts).bodies[0].name == 'demo_chassis'
    names = evidence.model_names(dict(src=src, opts=opts, gri='example'))
    assert names['links'] == ['demo_chassis']
    assert names['xacro_arguments_used'] == {'namespace': 'demo_'}


def test_omission_retains_graph_pose_and_source(source):
    original = source.read_bytes()
    ordinary = urdf.load(source, cfg={'drive': 0.5})
    omitted = urdf.load(source, cfg={'drive': 0.5}, omit_visual_markers=[RULE])
    assert [b.key for b in ordinary.bodies] == [b.key for b in omitted.bodies]
    for before, after in zip(ordinary.bodies, omitted.bodies):
        assert before.parent == after.parent
        np.testing.assert_array_equal(before.origin, after.origin)
        if before.key == 'marker':
            assert len(before.pieces) == 1 and after.pieces == []
        else:
            assert len(before.pieces) == len(after.pieces)
            for a, b in zip(before.pieces, after.pieces):
                np.testing.assert_array_equal(a.v, b.v)
                np.testing.assert_array_equal(a.f, b.f)
    child = next(b for b in omitted.bodies if b.key == 'child')
    assert child.origin == pytest.approx([np.cos(0.5), np.sin(0.5), 1])
    assert len(ordinary.joints) == len(omitted.joints) == 2
    for a, b in zip(ordinary.joints, omitted.joints):
        assert (a.name, a.type, a.parent, a.child, a.limit, a.mimic) == (
            b.name, b.type, b.parent, b.child, b.limit, b.mimic)
        np.testing.assert_array_equal(a.origin, b.origin)
        np.testing.assert_array_equal(a.axis, b.axis)
    assert 'marker, 1 sphere' in omitted.notes[0]
    assert RULE['why'] in omitted.notes[0]
    assert 'radius=0.002 m' in omitted.notes[0]
    assert ordinary.notes == []
    assert source.read_bytes() == original


def test_ordinary_loads_and_empty_opt_in(source):
    for kwargs in ({}, {'omit_visual_markers': None}, {'omit_visual_markers': []}):
        ir = urdf.load(source, **kwargs)
        assert [len(b.pieces) for b in ir.bodies] == [0, 1, 1]
        assert ir.notes == []


def test_box_and_multiple_visuals(source):
    source.write_text(source.read_text().replace(SPHERE, BOX + BOX))
    rule = dict(link='marker', why='Reviewed target', shape='box',
                count=2, size=[0.012, 0.001, 0.006])
    ir = urdf.load(source, omit_visual_markers=[rule])
    assert ir.bodies[1].pieces == []
    assert '2 box' in ir.notes[0]


@pytest.mark.parametrize('rules, message', [
    ([{**RULE, 'link': 'missing'}], 'unknown'),
    ([{**RULE, 'link': 'mark.*'}], 'exact name'),
    ([{**RULE, 'why': ''}], 'nonempty'),
    ([{**RULE, 'why': '  '}], 'nonempty'),
    ([RULE, RULE], 'duplicate'),
    ([{**RULE, 'count': 2}], 'expected 2'),
    ([{**RULE, 'count': True}], 'positive integer'),
    ([{**RULE, 'radius': 0.003}], 'mismatch'),
    ([{**RULE, 'radius': float('nan')}], 'positive finite'),
    ([{**RULE, 'radius': -1}], 'positive finite'),
    ([{**RULE, 'shape': 'mesh'}], 'sphere or box'),
    ([{**RULE, 'typo': True}], 'requires only'),
    ([{k: v for k, v in RULE.items() if k != 'radius'}], 'requires only'),
    ({'marker': RULE}, 'must be a list'),
    ([None], 'must be a dict'),
])
def test_invalid_declarations(source, rules, message):
    with pytest.raises(ValueError, match=message):
        urdf.load(source, omit_visual_markers=rules)


@pytest.mark.parametrize('visuals, count', [
    ('', 1),
    (BOX, 1),
    (SPHERE + '<visual><geometry><mesh filename="physical.stl"/></geometry></visual>', 2),
    ('<visual><geometry><sphere radius="0.002"/><mesh filename="physical.stl"/></geometry></visual>', 1),
    ('<visual><geometry/></visual>', 1),
])
def test_rejects_missing_changed_or_mixed_mesh_visuals(source, visuals, count):
    source.write_text(source.read_text().replace(SPHERE, visuals))
    with pytest.raises(ValueError, match='omit_visual_markers'):
        urdf.load(source, omit_visual_markers=[{**RULE, 'count': count}])


@pytest.mark.parametrize('fmt, cfg', [('urdf', None), ('xacro', None), ('xacro', 'ros2_control')])
def test_load_ir_plumbing(source, tmp_path, monkeypatch, fmt, cfg):
    res = SimpleNamespace(path=source, fmt=fmt, mesh_dir=None, repo_dir=tmp_path,
                          xacro_args={}, packages={})
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(xacro, 'expand', lambda *args: source)
    monkeypatch.setattr(xacro, 'packages', lambda *args: {})
    ir = build.load_ir(res, {'cfg': cfg, 'omit_visual_markers': [RULE]})
    assert ir.bodies[1].pieces == []
    assert len(ir.joints) == 2


def test_macro_supplied_visual_keeps_attribution_after_expansion(source, tmp_path, monkeypatch):
    res = SimpleNamespace(path=source, fmt='xacro', mesh_dir=None, repo_dir=tmp_path,
                          xacro_args={}, packages={})
    dep = SimpleNamespace(path=tmp_path / 'camera', repo_url='https://example.com/camera', commit='a' * 40)
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'resolve', lambda spec: dep)
    monkeypatch.setattr(xacro, 'expand', lambda *args: source)
    monkeypatch.setattr(xacro, 'packages', lambda *args: {})
    opts = {'packages': {'camera': 'camera-source'}, 'include_macro_notices': ['camera']}
    assert build.load_ir(res, opts).packages_used == [('camera', dep)]
    with pytest.raises(ValueError, match='unknown Xacro package'):
        build.load_ir(res, {**opts, 'include_macro_notices': ['sensor']})


def test_unused_palette_can_be_excluded_without_opening_it(tmp_path):
    palette = '$(find palette)/urdf/materials.urdf.xacro'
    src = tmp_path / 'arm.xacro'
    (tmp_path / 'link.xacro').write_text('<robot><link name="arm"/></robot>')
    src.write_text(f'<robot xmlns:xacro="http://ros.org/wiki/xacro"><xacro:include filename="{palette}"/>'
                   '<xacro:include filename="link.xacro"/></robot>')
    out = xacro.expand(src, tmp_path, omit_material_include=palette)
    assert '<link name="arm"' in out.read_text() and palette in src.read_text()
    with pytest.raises(ValueError, match='exactly one'):
        xacro.expand(src, tmp_path, omit_material_include=palette.replace('palette', 'other'))
    with pytest.raises(ValueError, match='material palette'):
        xacro.expand(src, tmp_path, omit_material_include='link.xacro')


def test_variant_selectors_are_local_to_one_expansion(tmp_path, monkeypatch):
    monkeypatch.setenv('LIDAR_TYPE', 'other')
    src = tmp_path / 'robot.xacro'
    src.write_text('<robot xmlns:xacro="http://ros.org/wiki/xacro">'
                   '<xacro:property name="type_id" value="$(env LIDAR_TYPE)"/>'
                   '<link name="${type_id}"/></robot>')
    assert 'name="SCLIDAR"' in xacro.expand(src, tmp_path, env_properties={'LIDAR_TYPE': 'SCLIDAR'}).read_text()
    assert 'name="other"' in xacro.expand(src, tmp_path).read_text()
    with pytest.raises(ValueError, match='exactly one'):
        xacro.expand(src, tmp_path, env_properties={'LIDAR': 'SCLIDAR'})
    with pytest.raises(ValueError, match='literal'):
        xacro.expand(src, tmp_path, env_properties={'LIDAR_TYPE': '$(env OTHER)'})
