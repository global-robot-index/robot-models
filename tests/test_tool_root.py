import numpy as np
import pytest

from gri_models.importers import urdf
from gri_models.ir import Body, Piece, RobotIR
from gri_models.processing.split import remove_export_speck


def test_detach_preserves_local_geometry_and_mimic(tmp_path):
    src = tmp_path / 'arm.urdf'
    src.write_text('''<robot name="arm">
      <link name="arm"/><link name="tool"/><link name="a"/><link name="b"/>
      <joint name="mount" type="fixed"><parent link="arm"/><child link="tool"/><origin xyz="1 2 3"/></joint>
      <joint name="left" type="prismatic"><parent link="tool"/><child link="a"/>
        <limit lower="0" upper=".04" effort="1" velocity="1"/></joint>
      <joint name="right" type="prismatic"><parent link="tool"/><child link="b"/>
        <limit lower="-.04" upper="0" effort="1" velocity="1"/><mimic joint="left" multiplier="-1"/></joint>
    </robot>''')
    tool = urdf.load(src, tool_root='tool', cfg={'left': .01})
    assert {b.name for b in tool.bodies} == {'tool', 'a', 'b'}
    assert tool.body('a').origin == pytest.approx([.01, 0, 0])
    assert tool.body('b').origin == pytest.approx([-.01, 0, 0])
    with pytest.raises(ValueError, match='fixed mount'):
        urdf.load(src, tool_root='a')


def test_speck_must_be_isolated():
    v = np.array([[0., 0, 0], [0, .01, 0], [.01, 0, 0], [1, 0, 0], [1, .0001, 0], [1, 0, .0001]])
    f = np.array([[0, 1, 2]] * 101 + [[3, 4, 5]])
    ir = RobotIR([Body('base', 'base', None, np.zeros(3), [Piece(v, f, np.ones(4))])], [])
    rule = dict(body='base', centre_m=[1, 0, 0], faces=1)
    f[0, 2] = 3
    with pytest.raises(ValueError):
        remove_export_speck(ir, rule)
    f[0, 2] = 2
    remove_export_speck(ir, rule)
    assert np.array_equal(ir.body('base').pieces[0].v, v[:3])
