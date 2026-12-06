"""Reject tampered geometry, scaling and dependency closures before candidate builds."""
import importlib.util
from pathlib import Path
import shutil

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / 'review' / 'hebi-robotics-r-series-actuator'
SPEC = importlib.util.spec_from_file_location('hebi_r8_preparation', PACKET / 'prepare.py')
prep = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prep)


@pytest.fixture
def closure(tmp_path):
    shutil.copytree(PACKET / 'sources' / 'prepared', tmp_path / 'prepared')
    return tmp_path / 'prepared'


def test_pinned_closure(closure):
    assert prep.verify(closure)['triangles'] == 35912


def test_removed_shell_or_modified_vertex_rejected(closure):
    path = closure / 'R8.stl'
    data = bytearray(path.read_bytes())
    data[100] ^= 1
    path.write_bytes(data)
    with pytest.raises(ValueError, match='hash mismatch'):
        prep.verify(closure)


@pytest.mark.parametrize('replacement', [
    'scale="1 1 1"',
    'scale="0.001 0.001 0.001"/><mesh filename="unverified.stl"',
])
def test_units_and_extra_dependency_rejected(closure, replacement):
    path = closure / 'r8.urdf'
    path.write_text(path.read_text().replace('scale="0.001 0.001 0.001"', replacement))
    with pytest.raises(ValueError, match='hash mismatch'):
        prep.verify(closure)
