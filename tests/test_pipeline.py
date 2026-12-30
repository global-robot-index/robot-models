"""Offline tests: no network, no robot_descriptions clones. Run: .venv/bin/python -m pytest -q"""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

import numpy as np
import pytest
import trimesh

from gri_models import policy
from gri_models.importers import mjcf, urdf
from gri_models.processing import explode, normalize, segmentation

ARM_MJCF = """
<mujoco model="arm">
  <compiler angle="radian"/>
  <worldbody>
    <body name="base_link">
      <geom type="cylinder" size="0.06 0.05" pos="0 0 0.05" rgba="0.2 0.2 0.2 1"/>
      <body name="shoulder_link" pos="0 0 0.1">
        <joint name="j1" type="hinge" axis="0 0 1" range="-3 3"/>
        <geom type="box" size="0.04 0.04 0.1" pos="0 0 0.1" rgba="0.8 0.8 0.8 1"/>
        <body name="forearm_link" pos="0 0 0.2">
          <joint name="j2" type="hinge" axis="0 1 0" range="-2 2"/>
          <geom type="box" size="0.03 0.03 0.1" pos="0 0 0.1"/>
          <body name="wrist_link" pos="0 0 0.2">
            <joint name="j3" type="hinge" axis="0 0 1"/>
            <geom type="sphere" size="0.03"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
</mujoco>
"""

ARM_URDF = """<?xml version="1.0"?>
<robot name="arm">
  <material name="grey"><color rgba="0.5 0.5 0.5 1"/></material>
  <link name="base_link"><visual><origin xyz="0 0 0.05"/><geometry><cylinder radius="0.06" length="0.1"/></geometry><material name="grey"/></visual></link>
  <link name="shoulder_link"><visual><origin xyz="0 0 0.1"/><geometry><mesh filename="package://arm_description/meshes/box.stl"/></geometry></visual></link>
  <link name="forearm_link"><visual><origin xyz="0 0 0.1"/><geometry><box size="0.06 0.06 0.2"/></geometry></visual></link>
  <joint name="j1" type="revolute"><parent link="base_link"/><child link="shoulder_link"/><origin xyz="0 0 0.1"/><axis xyz="0 0 1"/><limit lower="-3" upper="3" effort="1" velocity="1"/></joint>
  <joint name="j2" type="revolute"><parent link="shoulder_link"/><child link="forearm_link"/><origin xyz="0 0 0.2"/><axis xyz="0 1 0"/><limit lower="-2" upper="2" effort="1" velocity="1"/></joint>
</robot>
"""


@pytest.fixture
def arm_urdf(tmp_path: Path) -> Path:
    d = tmp_path / 'arm_description'
    (d / 'meshes').mkdir(parents=True)
    (d / 'urdf').mkdir()
    trimesh.creation.box(extents=[0.08, 0.08, 0.2]).export(d / 'meshes' / 'box.stl')
    p = d / 'urdf' / 'arm.urdf'
    p.write_text(ARM_URDF)
    return p


def test_mjcf_import_bodies_and_joints(tmp_path):
    p = tmp_path / 'arm.xml'
    p.write_text(ARM_MJCF)
    ir = mjcf.load(p)
    named = {b.name for b in ir.bodies if b.pieces}
    assert {'base_link', 'shoulder_link', 'forearm_link', 'wrist_link'} <= named
    j = {x.name: x for x in ir.joints}
    assert j['j1'].limit == pytest.approx((-3, 3))
    assert j['j3'].type == 'continuous'  # hinge without range
    assert j['j2'].origin == pytest.approx([0, 0, 0.3])


def test_urdf_import_resolves_package_paths(arm_urdf):
    ir = urdf.load(arm_urdf)
    assert not [n for n in ir.notes if n.startswith('missing')]
    b = {x.name: x for x in ir.bodies}
    assert len(b['shoulder_link'].pieces) == 1
    v = b['forearm_link'].pieces[0].v
    assert v[:, 2].max() == pytest.approx(0.5, abs=1e-6)  # 0.1 + 0.2 joint + 0.1 + 0.1 half box
    assert {j.name for j in ir.joints} == {'j1', 'j2'}


@pytest.mark.parametrize('version', ['1.0.1', '1.0.2', '2.0'])
def test_urdf_mislabelled_xml_declaration(arm_urdf, version):
    from lxml import etree
    raw = arm_urdf.read_bytes().replace(b'version="1.0"', f'version="{version}"'.encode())
    arm_urdf.write_bytes(raw)
    ir = urdf.load(arm_urdf)
    assert len(ir.joints) == 2 and any(version in n for n in ir.notes)
    assert arm_urdf.read_bytes() == raw
    arm_urdf.write_bytes(raw.replace(b'</robot>', b'</wrong>'))
    with pytest.raises(etree.XMLSyntaxError):
        urdf.load(arm_urdf)


def test_urdf_cfg_moves_child(arm_urdf):
    rest = urdf.load(arm_urdf)
    bent = urdf.load(arm_urdf, cfg={'j2': 1.0})
    a = {x.name: x for x in rest.bodies}['forearm_link'].pieces[0].v.mean(0)
    b = {x.name: x for x in bent.bodies}['forearm_link'].pieces[0].v.mean(0)
    assert np.linalg.norm(a - b) > 0.05


def test_normalize_y_up_ground_and_centre(arm_urdf):
    n = normalize.normalize(urdf.load(arm_urdf), upright=False, yaw_deg=0, scale=1)
    allv = np.vstack([v for v, _, _ in n['meshes'].values()])
    assert allv[:, 1].min() == pytest.approx(0, abs=1e-6)  # feet on y=0
    assert n['size'][1] == pytest.approx(0.5, abs=1e-3)  # height along +y
    assert abs(allv[:, 0].min() + allv[:, 0].max()) < 1e-6
    j = {x['name']: x for x in n['joints']}
    assert j['j1']['axis'] == pytest.approx([0, 1, 0], abs=1e-6)  # z-up axis became y-up


def test_explode_vectors_follow_chain():
    parent = {'a': None, 'b': 'a', 'c': 'b'}
    gp = explode.geo_parent_map(parent, {'a', 'b', 'c'})
    cent = {'a': np.zeros(3), 'b': np.array([0, .2, 0]), 'c': np.array([0, .4, 0])}
    ex = explode.vectors(gp, cent, cent, 1.0)
    assert np.allclose(ex['a'], 0)
    assert ex['c'][1] > ex['b'][1] > 0  # deeper links travel further, along the chain


def test_segmentation_humanoid_and_overrides():
    names = {'k1': 'pelvis', 'k2': 'left_knee_link', 'k3': 'head_link', 'k4': 'right_wrist_yaw_link'}
    depth = {'k1': 0, 'k2': 2, 'k3': 1, 'k4': 4}
    parts = segmentation.assign('humanoid', names, depth, None)
    assert parts['k2'] == 'leg' and parts['k3'] == 'head'
    parts = segmentation.assign('humanoid', names, depth, {'pelvis': 'body'})
    assert parts['k1'] == 'body'
    assert set(parts.values()) <= set(segmentation.FIELDS['humanoid']) | {'body', 'torso', 'joint'}


@pytest.mark.parametrize('spdx,status', [
    ('Apache-2.0', 'allowed'), ('BSD-3-Clause', 'allowed'), ('MIT', 'allowed'), ('CC-BY-4.0', 'allowed'),
    ('CC-BY-SA-4.0', 'share-alike'), ('GPL-3.0', 'review'), (None, 'review'),
    ('CC-BY-NC-4.0', 'blocked'), ('CC-BY-NC-ND-4.0', 'blocked'),
])
def test_licence_policy(spdx, status):
    assert policy.license_status(spdx) == status


def test_detect_spdx():
    assert policy.detect_spdx('Apache License\nVersion 2.0, January 2004') == 'Apache-2.0'
    assert policy.detect_spdx('Permission is hereby granted, free of charge, to any person') == 'MIT'
    assert policy.detect_spdx('Redistribution and use in source and binary forms ... Neither the name') == 'BSD-3-Clause'
    assert policy.detect_spdx('木兰宽松许可证， 第2版\n木兰宽松许可证， 第2版') == 'MulanPSL-2.0'
    assert policy.license_status('MulanPSL-2.0') == 'allowed'
    assert policy.detect_spdx('开放原子开放硬件许可证 第一版\nOpenAtom Open Hardware License, Version 1.0') == 'OpenAtom-OHL-1.0'
    assert policy.license_status('OpenAtom-OHL-1.0') == 'allowed'


def test_modes_by_fidelity():
    assert 'joints' in policy.modes(3, 5, 6, False)
    assert 'joints' not in policy.modes(1, 1, 0, False)
    assert 'explode' not in policy.modes(1, 1, 0, False)  # a single reconstructed shell cannot explode
    assert 'internals' not in policy.modes(2, 4, 0, True)  # never for AI / reconstructed models


def test_built_packages_follow_schema():
    root = Path(__file__).resolve().parents[1] / 'robots'
    manifests = sorted(root.glob('*/manifest.json'))
    if not manifests:
        pytest.skip('no packages built')
    for p in manifests:
        m = json.loads(p.read_text())
        assert m['schema'] == 'gri-robot-package/1'
        nodes = {b['node'] for b in m['bodies']}
        assert all(n in nodes for part in m['parts'] for n in part['nodes'])
        assert all(n in nodes for j in m['joints'] for n in j['moves'])
        assert m['provenance']['ai']['used'] is False or m['fidelity']['level'] <= 2
        if m['provenance'].get('origin') == 'photo-illustration':
            assert m['provenance']['ai']['used'] is True and m['fidelity']['level'] == 1
            assert m['license_info'] == {'spdx': None, 'status': 'editorial-view-only'}
            assert m['modes'] == ['orbit'] and not m['joints'] and not m.get('explode_note')
            assert m['credit'] and m['limitations'] and m['source_url']
            continue
        assert m['license_info']['status'] in ('allowed', 'share-alike', 'review', 'blocked', 'maker-cad')
        assert m['explode_note']


def test_hand_segmentation_palm_and_pinky():
    from gri_models.processing.segmentation import assign
    names = {'b': 'base_link', 'p1': 'pinky_proximal', 'p2': 'pinky_distal', 'i1': 'index_proximal',
             't1': 'thumb_proximal', 'w': 'rh_forearm'}
    parent = {'w': None, 'b': 'w', 'p1': 'b', 'p2': 'p1', 'i1': 'b', 't1': 'b'}
    out = assign('dexterous-hand', names, {k: 0 for k in names}, parent=parent)
    assert out == {'b': 'palm', 'p1': 'fingers', 'p2': 'fingers', 'i1': 'fingers', 't1': 'thumb', 'w': 'wrist'}


def test_cobot_forearm_not_wrist():
    from gri_models.processing.segmentation import assign
    names = {k: f'J{i}_link' for i, k in enumerate(['a', 'b', 'c', 'd', 'e', 'f', 'g'])}
    depth = {k: i for i, k in enumerate(names)}
    sizes = {'a': 0.2, 'b': 0.25, 'c': 0.69, 'd': 0.25, 'e': 0.44, 'f': 0.16, 'g': 0.1}
    out = assign('cobot', names, depth, sizes=sizes)
    assert out['e'] == 'arm' and out['f'] == 'wrist' and out['g'] == 'flange' and out['a'] == 'base'
    # an ordinary spherical wrist keeps its label
    sizes.update(e=0.14, f=0.15)
    assert assign('cobot', names, depth, sizes=sizes)['e'] == 'wrist'


def test_weld_keeps_imprinted_colours_apart():
    from gri_models.processing.export import weld
    # a yellow panel and a black letter sharing the edge (1,0)-(1,1): duplicated boundary vertices
    v = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [1, 0, 0], [2, 0, 0], [1, 1, 0]], float)
    f = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6]])
    c = np.array([[220, 220, 0, 255]] * 4 + [[0, 0, 0, 255]] * 3, np.uint8)
    out = weld(trimesh.Trimesh(vertices=v, faces=f, vertex_colors=c, process=False))
    cols = out.visual.vertex_colors[out.faces]
    assert (cols[:2, :, :3] == [220, 220, 0]).all() and (cols[2, :, :3] == 0).all()
    assert len(out.vertices) == 7  # nothing merged across the colour boundary
    same = weld(trimesh.Trimesh(vertices=v, faces=f, vertex_colors=np.full((7, 4), 200, np.uint8), process=False))
    assert len(same.vertices) == 5  # same colour: duplicates merge as before


def test_urdf_mesh_colours_win_only_when_asked(tmp_path):
    d = tmp_path / 'paint_description'
    (d / 'meshes').mkdir(parents=True)
    box = trimesh.creation.box(extents=[0.1, 0.1, 0.1])
    box.visual.vertex_colors = [200, 30, 30, 255]
    box.export(d / 'meshes' / 'red.ply')
    p = d / 'robot.urdf'
    p.write_text('<?xml version="1.0"?><robot name="paint">'
                 '<material name="blue"><color rgba="0.1 0.1 0.8 1"/></material>'
                 '<link name="base_link"><visual><geometry><mesh filename="package://paint_description/meshes/red.ply"/>'
                 '</geometry><material name="blue"/></visual></link></robot>')
    urdf_colour = urdf.load(p).bodies[0].pieces[0].rgba
    mesh_colour = urdf.load(p, mesh_colours=True).bodies[0].pieces[0].rgba
    assert urdf_colour[2] > urdf_colour[0]  # default: the URDF material wins
    assert mesh_colour[0] > mesh_colour[2]  # as RViz shows it: the mesh keeps its own colour


def test_urdf_package_paths_fall_back_to_known_packages(tmp_path):
    # the package folder has a different name than the package (e.g. a repo named after the robot)
    d = tmp_path / 'some_repo_folder'
    (d / 'meshes').mkdir(parents=True)
    trimesh.creation.box(extents=[0.1, 0.1, 0.1]).export(d / 'meshes' / 'box.stl')
    u = tmp_path / 'elsewhere' / 'robot.urdf'
    u.parent.mkdir()
    u.write_text('<?xml version="1.0"?><robot name="r"><link name="base_link"><visual><geometry>'
                 '<mesh filename="package://my_description/meshes/box.stl"/></geometry></visual></link></robot>')
    assert [n for n in urdf.load(u).notes if n.startswith('missing')]
    ir = urdf.load(u, packages={'my_description': str(d)})
    assert not [n for n in ir.notes if n.startswith('missing')]
    assert len(ir.bodies[0].pieces) == 1


def test_declared_license_records_where_it_was_declared(tmp_path, monkeypatch):
    from gri_models import build
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    out = build.declared_license({'spdx': 'BSD-3-Clause', 'where': ['package.xml: <license>BSD-3-Clause</license>']})
    text = out.read_text()
    assert text.startswith('BSD-3-Clause, as declared by the repository owner')
    assert '- package.xml: <license>BSD-3-Clause</license>' in text
    assert 'Redistribution and use in source and binary forms' in text
    assert policy.detect_spdx(text) == 'BSD-3-Clause'


def test_combined_license_keeps_every_notice(tmp_path, monkeypatch):
    from gri_models import build
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    repo = tmp_path / 'repo'
    (repo / 'pkg').mkdir(parents=True)
    bsd = 'BSD 3-Clause License\n\nCopyright (c) {}\nAll rights reserved.\n\nRedistribution and use in source and binary forms ...'
    (repo / 'LICENSE').write_text(bsd.format('2026, Maker'))
    (repo / 'pkg' / 'LICENSE').write_text(bsd.format('2022, Contractor'))
    text = build.combined_license(repo, ['LICENSE', 'pkg/LICENSE']).read_text()
    assert '2026, Maker' in text and '2022, Contractor' in text and '== pkg/LICENSE ==' in text
    assert policy.detect_spdx(text) == 'BSD-3-Clause'


def test_linear_colours_become_display_values():
    from gri_models.build import linear_to_display
    # KUKA's Blender export stores orange 255/89/0 as linear (1, 0.0999, 0)
    out = linear_to_display([1.0, 0.0999, 0.0, 0.5])
    assert np.allclose(np.round(out[:3] * 255), [255, 89, 0])
    assert out[3] == 0.5
    assert np.allclose(linear_to_display([0.03310477, 0.03310477, 0.03310477])[:3] * 255, 51, atol=0.5)


def test_linear_colours_only_for_matching_links(tmp_path, monkeypatch):
    from gri_models import build
    # Franka: the arm files store linear colours, the hand file display values
    for n in ('link0', 'hand'):
        trimesh.creation.box(extents=[0.05, 0.05, 0.2]).export(tmp_path / f'{n}.stl')
    u = tmp_path / 'robot.urdf'
    u.write_text(textwrap.dedent('''\
        <?xml version="1.0"?><robot name="r">
          <material name="dark"><color rgba="0.0331 0.0331 0.0331 1"/></material>
          <link name="link0"><visual><geometry><mesh filename="link0.stl"/></geometry><material name="dark"/></visual></link>
          <link name="hand"><visual><geometry><mesh filename="hand.stl"/></geometry><material name="dark"/></visual></link>
          <joint name="j" type="fixed"><parent link="link0"/><child link="hand"/><origin xyz="0 0 0.2"/></joint>
        </robot>'''))
    seen = {}
    real = build.linear_to_display
    monkeypatch.setattr(build, 'linear_to_display', lambda c: seen.setdefault(len(seen), real(c)))
    ir = build.load_ir(build.resolve(f'file:{u}'), {})
    names = {b.name for b in ir.bodies}
    assert names == {'link0', 'hand'}
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')
    m = build.build(dict(gri='t-colour', cat='cobot', src=f'file:{u}', variant='t', author='t', origin='lab',
                         license='MIT', opts=dict(colours_linear=r'^link\d$')), render=False)
    assert len(seen) == 1  # only link0's piece was converted
    assert any(n.endswith('for link0') for n in m['provenance']['import_notes'])


def test_urdf_package_folder_next_to_the_urdf(tmp_path):
    # onshape-to-robot exports write package://assets/x.stl with assets/ beside the URDF
    (tmp_path / 'deep' / 'urdf' / 'assets').mkdir(parents=True)
    trimesh.creation.box(extents=[0.1, 0.1, 0.1]).export(tmp_path / 'deep' / 'urdf' / 'assets' / 'box.stl')
    u = tmp_path / 'deep' / 'urdf' / 'robot.urdf'
    u.write_text('<?xml version="1.0"?><robot name="r"><link name="base_link"><visual><geometry>'
                 '<mesh filename="package://assets/box.stl"/></geometry></visual></link></robot>')
    ir = urdf.load(u)
    assert not [n for n in ir.notes if n.startswith('missing')]


def test_motion_keeps_closed_linkages_still(tmp_path, monkeypatch):
    from gri_models import build
    from gri_models.sources import resolve as res_mod
    # a base, a motor arm (actuated) and a rod on a passive joint: only the motor may be animated
    for n in ('base', 'arm', 'rod'):
        trimesh.creation.box(extents=[0.05, 0.05, 0.2]).export(tmp_path / f'{n}.stl')
    u = tmp_path / 'robot.urdf'
    u.write_text(textwrap.dedent('''\
        <?xml version="1.0"?><robot name="r">
          <link name="base"><visual><geometry><mesh filename="base.stl"/></geometry></visual></link>
          <link name="arm"><visual><geometry><mesh filename="arm.stl"/></geometry></visual></link>
          <link name="rod"><visual><geometry><mesh filename="rod.stl"/></geometry></visual></link>
          <joint name="motor" type="revolute"><parent link="base"/><child link="arm"/><origin xyz="0 0 0.2"/>
            <axis xyz="0 1 0"/><limit lower="-1" upper="1" effort="1" velocity="1"/></joint>
          <joint name="passive_1" type="revolute"><parent link="arm"/><child link="rod"/><origin xyz="0 0 0.2"/>
            <axis xyz="1 0 0"/><limit lower="-3" upper="3" effort="1" velocity="1"/></joint>
        </robot>'''))
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')
    m = build.build(dict(gri='t-motion', cat='service', src=f'file:{u}', variant='t', author='t', origin='lab',
                         license='MIT', opts=dict(motion=r'motor')), render=False)
    assert [j['name'] for j in m['joints']] == ['motor']
    assert any(n.startswith('motion: 1 joints') for n in m['provenance']['import_notes'])


def test_published_joint_ranges_and_corrected_mesh_paths(tmp_path, monkeypatch):
    from gri_models import build
    from gri_models.importers import urdf
    for n in ('base', 'arm_real'):
        trimesh.creation.box(extents=[0.05, 0.05, 0.2]).export(tmp_path / f'{n}.stl')
    u = tmp_path / 'robot.urdf'
    u.write_text(textwrap.dedent('''\
        <?xml version="1.0"?><robot name="r">
          <link name="base"><visual><geometry><mesh filename="base.stl"/></geometry></visual></link>
          <link name="arm"><visual><geometry><mesh filename="package://wrong_pkg/arm.stl"/></geometry></visual></link>
          <joint name="spin" type="continuous"><parent link="base"/><child link="arm"/><origin xyz="0 0 0.2"/>
            <axis xyz="0 0 1"/></joint>
        </robot>'''))
    # a wrong mesh path is missing unless corrected, and the correction is recorded
    assert any('missing mesh' in n for n in urdf.load(u).notes)
    ir = urdf.load(u, renames={'package://wrong_pkg/arm.stl': str(tmp_path / 'arm_real.stl')})
    assert len(ir.bodies[1].pieces) == 1 and any('mesh path corrected' in n for n in ir.notes)
    # a continuous joint gets the maker's range
    u.write_text(u.read_text().replace('package://wrong_pkg/arm.stl', 'arm_real.stl'))
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')
    m = build.build(dict(gri='t-limits', cat='service', src=f'file:{u}', variant='t', author='t', origin='lab',
                         license='MIT', opts=dict(joint_limits={'spin': (-1.5, 1.5)})), render=False)
    assert [(j['type'], j['limit']) for j in m['joints']] == [('revolute', [-1.5, 1.5])]
    assert any(n.startswith("joint ranges from the maker's") for n in m['provenance']['import_notes'])


def test_coupled_joints_follow_their_leader(tmp_path, monkeypatch):
    from gri_models import build
    # URDF <mimic>: a gripper finger follows the other one
    for n in ('palm', 'left', 'right'):
        trimesh.creation.box(extents=[0.02, 0.02, 0.06]).export(tmp_path / f'{n}.stl')
    u = tmp_path / 'g.urdf'
    u.write_text(textwrap.dedent('''\
        <?xml version="1.0"?><robot name="g">
          <link name="palm"><visual><geometry><mesh filename="palm.stl"/></geometry></visual></link>
          <link name="left"><visual><geometry><mesh filename="left.stl"/></geometry></visual></link>
          <link name="right"><visual><geometry><mesh filename="right.stl"/></geometry></visual></link>
          <joint name="finger" type="prismatic"><parent link="palm"/><child link="left"/><origin xyz="0.03 0 0.06"/>
            <axis xyz="1 0 0"/><limit lower="0" upper="0.02" effort="1" velocity="1"/></joint>
          <joint name="finger_mirror" type="prismatic"><parent link="palm"/><child link="right"/><origin xyz="-0.03 0 0.06"/>
            <axis xyz="1 0 0"/><limit lower="-0.02" upper="0" effort="1" velocity="1"/><mimic joint="finger" multiplier="-1"/></joint>
        </robot>'''))
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')
    m = build.build(dict(gri='t-mimic', cat='dexterous-hand', src=f'file:{u}', variant='t', author='t', origin='lab',
                         license='MIT'), render=False)
    j = {x['name']: x for x in m['joints']}
    assert 'mimic' not in j['finger']
    assert j['finger_mirror']['mimic'] == {'joint': 'finger', 'multiplier': -1.0, 'offset': 0.0}
    from gri_models.publish import db_meta
    meta = {x['name']: x for x in db_meta(m)['joints']}
    assert meta['finger_mirror']['mimic']['joint'] == 'finger' and 'mimic' not in meta['finger']
    # optional fields reach the site only when set, so other models keep their version
    assert 'not_shown' not in m and 'not_shown' not in db_meta(m)
    m2 = build.build(dict(gri='t-mimic', cat='dexterous-hand', src=f'file:{u}', variant='t', author='t', origin='lab',
                          license='MIT', not_shown=['depth']), render=False)
    assert m2['not_shown'] == ['depth'] and db_meta(m2)['not_shown'] == ['depth']
    # MJCF <equality><joint>: q1 = c0 + c1 * q2
    p = tmp_path / 'arm.xml'
    p.write_text(ARM_MJCF.replace('</worldbody>', '</worldbody><equality><joint joint1="j3" joint2="j2" polycoef="0.1 0.5 0 0 0"/></equality>'))
    ir = mjcf.load(p)
    assert {x.name: x for x in ir.joints}['j3'].mimic == ('j2', pytest.approx(0.5), pytest.approx(0.1))


def test_reference_collector_skips_qr_codes_and_cms_page_numbers():
    from PIL import Image, ImageDraw
    from gri_models.review import references as R
    qr = Image.new('RGB', (400, 400), 'white')
    d = ImageDraw.Draw(qr)
    for i in range(0, 400, 40):
        for j in range(0, 400, 40):
            if (i * 7 + j * 3) % 80 < 40:
                d.rectangle([i, j, i + 39, j + 39], fill='black')
    shot = Image.new('RGB', (400, 400), 'white')
    ImageDraw.Draw(shot).ellipse([80, 40, 320, 360], fill=(200, 200, 205))
    for k in range(60):
        ImageDraw.Draw(shot).line([100 + k, 100, 100 + k, 300], fill=(60 + 2 * k, 60 + 2 * k, 70 + 2 * k))
    assert R.two_tone(qr) and not R._ok(qr)
    assert not R.two_tone(shot) and R._ok(shot)
    assert R.other_model('https://www.estun.com/zxfzxl/347.html', ['ier20']) is None
    assert R.other_model('https://www.ufactory.cc/products/ufactory-850', ['xarm']) == '850'


def test_package_licences_ship_with_geometry_from_other_repositories(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from gri_models import build
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    main_repo, other = tmp_path / 'arm', tmp_path / 'grippers'
    (other / 'grippers' / 'desc' / 'meshes').mkdir(parents=True)
    main_repo.mkdir()
    (main_repo / 'LICENSE').write_text('BSD 3-Clause License\n\nCopyright (c) 2018, Arm maker')
    (other / 'LICENSE').write_text('BSD 3-Clause License\n\nCopyright (c) 2026, Gripper maker')
    (other / 'grippers' / 'LICENSE').write_text('BSD 3-Clause License\n\nCopyright (c) 2022, Integrator')
    (other / 'grippers' / 'desc' / 'README.md').write_text('not a notice')
    r = SimpleNamespace(repo_dir=other, path=other / 'grippers' / 'desc', repo_url='https://github.com/x/grippers', commit='a' * 40)
    assert [p.relative_to(other).as_posix() for p in build.package_notices(r)] == ['LICENSE', 'grippers/LICENSE']
    text = build.with_package_licences(main_repo / 'LICENSE', 'https://github.com/x/arm LICENSE', [('desc', r)]).read_text()
    assert text.startswith('== https://github.com/x/arm LICENSE ==\n\nBSD 3-Clause License')
    assert 'Copyright (c) 2026, Gripper maker' in text and 'Copyright (c) 2022, Integrator' in text
    assert '== https://github.com/x/grippers grippers/LICENSE (at aaaaaaaaaaaa) ==' in text


def test_readme_index_omits_private_views(tmp_path, monkeypatch):
    import json
    from gri_models import readmes
    monkeypatch.setattr(readmes, 'ROBOTS', tmp_path)
    monkeypatch.setattr(readmes, '_names', lambda keys: {})
    monkeypatch.setattr(readmes, '_live', lambda: {'photo': '123456789abc'})
    for k, fields in [('photo', {'provenance': {'origin': 'photo-illustration'}}),
                      ('cad', {'access': {'class': 'maker-cad'}})]:
        (tmp_path / k).mkdir()
        (tmp_path / k / 'manifest.json').write_text(json.dumps(fields))
    readmes.main()
    assert '0 packages' in (tmp_path / 'README.md').read_text()
    assert not list(tmp_path.glob('*/README.md'))


def test_package_page_credits_the_original_source():
    import json
    from gri_models import readmes
    m = json.loads((readmes.ROBOTS / 'universal-robots-ur5e' / 'manifest.json').read_text())
    text = readmes.page('universal-robots-ur5e', m, 'Universal Robots UR5e', 'abc123def456')
    p = m['provenance']
    assert f"{p['repository']}/blob/{p['commit']}/{p['file']}" in text
    assert '[LICENSE](LICENSE)' in text and p['author'] in text
    assert 'https://globalrobotindex.com/en/robots/universal-robots-ur5e#model3d' in text
    assert 'universal-robots-ur5e--abc123def456.glb' in text
