"""gri_models.processing.split.repeated_component: drop a second export of one CAD instance."""
import csv

import numpy as np
import pytest

from gri_models.ir import Body, Joint, Piece, RobotIR
from gri_models.processing import split

INSTANCE = 'motor-1/foot.stp-1'

# A nondegenerate tetrahedron, in metres.
V = np.array([[0.0, 0.0, 0.0], [0.02, 0.0, 0.0], [0.0, 0.02, 0.0], [0.0, 0.0, 0.02]])
F = np.array([[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]], dtype=np.int64)
RGBA = np.array([0.5, 0.5, 0.5, 1.0])


def _piece(offset=0.0, vertices=None):
    v = np.array(vertices, float) if vertices is not None else np.array(V, float)
    return Piece(v + offset, F.copy(), RGBA.copy())


def _robot(child_offset=1e-6, child_vertices=None, grandchild=False):
    root = Body(key='root', name='base', parent=None, origin=np.zeros(3))
    parent = Body(key='fa', name='frame_a', parent='root', origin=np.zeros(3), pieces=[_piece()])
    child = Body(key='fb', name='frame_b', parent='fa', origin=np.array([child_offset, 0.0, 0.0]),
                 pieces=[_piece(offset=child_offset if child_vertices is None else 0.0,
                                vertices=child_vertices)])
    bodies = [root, parent, child]
    joints = [Joint(name='j_ab', type='fixed', parent='fa', child='fb',
                    origin=np.array([child_offset, 0.0, 0.0]), axis=np.array([0.0, 0.0, 1.0]))]
    if grandchild:
        bodies.append(Body(key='fc', name='frame_c', parent='fb', origin=np.zeros(3), pieces=[]))
    return RobotIR(bodies=bodies, joints=joints, source_format='urdf')


def _export(tmp_path, child_component=INSTANCE):
    path = tmp_path / 'sw_export.csv'
    with path.open('w', newline='', encoding='utf-8') as fh:
        csv.writer(fh).writerows([
            ['Link Name', 'SW Components', 'Parent', 'Joint Type'],
            ['frame_a', INSTANCE, 'base', 'fixed'],
            ['frame_b', child_component, 'frame_a', 'fixed'],
        ])
    return path


def test_removes_only_child_visual_and_keeps_frames(tmp_path):
    ir = _robot()  # child tetrahedron copies the parent's, 1 micron offset in +x
    src = ir.body('fa').pieces[0]
    before = (src.v.copy(), src.f.copy(), src.rgba.copy())

    split.repeated_component(ir, _export(tmp_path), 'frame_a', 'frame_b')

    assert ir.body('fb').pieces == []
    src = ir.body('fa').pieces[0]
    assert np.array_equal(src.v, before[0])
    assert np.array_equal(src.f, before[1])
    assert np.array_equal(src.rgba, before[2])
    assert {b.key for b in ir.bodies} == {'root', 'fa', 'fb'}
    assert {b.name for b in ir.bodies if b.key in ('fa', 'fb')} == {'frame_a', 'frame_b'}
    assert len(ir.joints) == 1
    assert (ir.joints[0].name, ir.joints[0].type, ir.joints[0].parent, ir.joints[0].child) == \
        ('j_ab', 'fixed', 'fa', 'fb')
    assert len(ir.notes) == 1
    assert INSTANCE in ir.notes[0] and 'frame_b' in ir.notes[0]


def test_rejects_distinct_component_in_csv(tmp_path):
    ir = _robot()
    with pytest.raises(ValueError, match='CAD export does not identify'):
        split.repeated_component(ir, _export(tmp_path, child_component='motor-1/foot.stp-2'),
                                 'frame_a', 'frame_b')
    assert len(ir.body('fb').pieces) == 1


def test_rejects_moved_child(tmp_path):
    ir = _robot(child_offset=1e-3)  # 1 mm away, far beyond the 3 micron tolerance
    with pytest.raises(ValueError, match='vertices disagree in world space'):
        split.repeated_component(ir, _export(tmp_path), 'frame_a', 'frame_b')
    assert len(ir.body('fb').pieces) == 1


def test_rejects_non_terminal_child(tmp_path):
    ir = _robot(grandchild=True)
    with pytest.raises(ValueError, match='fixed terminal frame'):
        split.repeated_component(ir, _export(tmp_path), 'frame_a', 'frame_b')
    assert len(ir.body('fb').pieces) == 1


def test_rejects_corner_mismatch_of_100_um(tmp_path):
    moved = np.array(V, float)
    moved[0, 0] += 1e-4  # one triangle corner 0.0001 m off, the rest exact
    ir = _robot(child_vertices=moved)
    with pytest.raises(ValueError, match='vertices disagree in world space'):
        split.repeated_component(ir, _export(tmp_path), 'frame_a', 'frame_b')
    assert len(ir.body('fb').pieces) == 1
