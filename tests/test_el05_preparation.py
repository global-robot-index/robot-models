"""Offline rejection checks, plus opt-in real STEP/independent-process integration.

EL05_INPUT points to the audited scratch input folder; EL05_PYTHON to isolated OCP.
"""
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('prepare_el05', ROOT / 'ops/prepare_el05.py')
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


def test_source_and_shape_must_match_before_ocp_or_output(tmp_path):
    source, notice = tmp_path / 'wrong.step', tmp_path / 'LICENSE'
    source.write_bytes(b'wrong STEP')
    notice.write_bytes(b'wrong licence')
    with pytest.raises(ValueError, match='hash'):
        prep.prepare(source, notice, tmp_path / 'output')
    assert not (tmp_path / 'output').exists()
    for expected in (prep.STEP_SHA, prep.FINGERPRINT, prep.LICENSE_SHA):
        with pytest.raises(ValueError, match='hash'):
            prep.check_hash(b'altered', expected)


@pytest.mark.parametrize('named', [[], [('EL05_L6', object())],
                                    [('EL05_L5', object()), ('EL05_L5', object())]])
def test_name_is_exact_and_unique(named):
    with pytest.raises(ValueError, match='exactly one'):
        prep.select(named)


def test_selector_not_enumeration_order():
    shape = object()
    assert prep.select([('other', object()), ('EL05_L5', shape)]) is shape
    assert prep.select([('EL05_L5', shape), ('other', object())]) is shape


def stl_at_bounds(scale=1, offset=0):
    lo, hi = prep.BOUNDS_MM[:3] / 1000, prep.BOUNDS_MM[3:] / 1000
    points = (np.array([lo, hi, [lo[0], hi[1], lo[2]]]) + offset) * scale
    return b'\0' * 80 + struct.pack('<I', 1) + struct.pack('<12fH', 0, 0, 1, *points.flatten(), 0)


@pytest.mark.parametrize('data', [stl_at_bounds(1000), stl_at_bounds(0.001), stl_at_bounds(offset=0.1)])
def test_units_and_absolute_placement_fail_closed(data):
    with pytest.raises(ValueError, match='units or original placement'):
        prep.mesh_metrics(data)


def test_truncated_and_nonfinite_stl_rejected():
    with pytest.raises(ValueError, match='size'):
        prep.mesh_metrics(stl_at_bounds()[:-1])
    data = bytearray(stl_at_bounds())
    struct.pack_into('<f', data, 96, float('nan'))
    with pytest.raises(ValueError, match='nonfinite'):
        prep.mesh_metrics(data)


def test_real_preparation_and_closed_dependencies(tmp_path):
    source, python = os.environ.get('EL05_INPUT'), os.environ.get('EL05_PYTHON')
    if not source or not python:
        pytest.skip('set EL05_INPUT and EL05_PYTHON for pinned real-source integration')
    source = Path(source)
    out = tmp_path / 'runs'
    subprocess.run([python, str(ROOT / 'ops/prepare_el05.py'),
                    '--step', str(source / 'a3-CAD.step'), '--license', str(source / 'edulite-LICENSE'),
                    '--output', str(out), '--test'], check=True)
    package = out / 'a'
    result = prep.verify_closure(package)
    assert result['triangles'] == 205508
    assert result['zero_area_triangles_float32'] >= 4  # float32 may introduce additional degeneracy
    manifest = json.loads((package / 'preparation.json').read_text())
    assert manifest['selector']['counts'] == [1, 6, 647]
    assert manifest['tessellation']['zero_area_triangles_retained'] == 4
    assert manifest['units'] == {'source': 'm', 'ocp': 'mm', 'mesh': 'm', 'export_scale': 0.001}
    assert manifest['placement']['shape_location_matrix_mm'] == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    # A valid STEP with an unexpected geometric fingerprint must fail before writing.
    rejected = tmp_path / 'rejected-shape'
    code = ('import runpy; from pathlib import Path; '
            f'm = runpy.run_path({str(ROOT / "ops/prepare_el05.py")!r}); '
            'm["prepare"].__globals__["FINGERPRINT"] = "0" * 64; '
            f'm["prepare"](Path({str(source / "a3-CAD.step")!r}), '
            f'Path({str(source / "edulite-LICENSE")!r}), Path({str(rejected)!r}))')
    failure = subprocess.run([python, '-c', code], capture_output=True, text=True)
    assert failure.returncode != 0 and 'hash mismatch' in failure.stderr
    assert not rejected.exists()
    # Even if a manifest's hash is updated, reject a changed scale or external mesh dependency.
    original = (package / 'el05.urdf').read_text()
    for altered in (original.replace('el05.stl', '../outside.stl'),
                    original.replace('scale="1 1 1"', 'scale="0.001 0.001 0.001"')):
        (package / 'el05.urdf').write_text(altered)
        manifest['outputs']['el05.urdf'] = prep.sha(altered.encode())
        (package / 'preparation.json').write_bytes(prep.encoded(manifest))
        with pytest.raises(ValueError, match='URDF/units/closure'):
            prep.verify_closure(package)


def test_candidate_real_file_provenance_and_standard_import():
    from catalog import CATALOG
    from gri_models.importers import urdf
    from gri_models.policy import modes

    entries = [e for e in CATALOG if e['gri'] == 'robstride-edulite-05']
    assert len(entries) == 1
    entry = entries[0]
    assert entry['src'] == ('git:https://github.com/global-robot-index/robot-models@'
                            'fe3abd67dae27850a0cef7e8a52e09bbea55ef3c:'
                            'review/robstride-edulite-05/sources/prepared/el05.urdf')
    assert entry['origin'] == 'gri' and 'RobStride (STEP geometry)' in entry['author']
    assert entry['license'] == 'MIT AND Apache-2.0'
    package = ROOT / 'review/robstride-edulite-05/sources/prepared'
    assert prep.verify_closure(package)['zero_area_triangles_float32'] == 4
    manifest = json.loads((package / 'preparation.json').read_bytes())
    assert manifest['converter']['sha256'] == prep.sha((ROOT / 'ops/prepare_el05.py').read_bytes())
    for notice in entry['license_file']:
        assert (ROOT / notice).is_file()
    ir = urdf.load(package / 'el05.urdf')
    assert len(ir.bodies) == 1 and not ir.joints
    piece = ir.bodies[0].pieces[0]
    assert len(piece.f) == 205508
    triangles = piece.v[piece.f]
    area = np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0],
                                   triangles[:, 2] - triangles[:, 0]), axis=1)
    assert np.count_nonzero(area == 0) == 4
    assert np.allclose(np.r_[piece.v.min(axis=0), piece.v.max(axis=0)] * 1000, prep.BOUNDS_MM, atol=0.025)
    assert entry['opts']['explode'] == 0 and entry['opts']['motion'] == r'(?!)'
    assert not entry['opts']['internals']
    assert [m for m in modes(3, 1, 0, False) if m != 'explode'] == ['orbit']
