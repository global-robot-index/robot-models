"""Offline fail-closed checks and opt-in pinned STEP reproducibility in isolated OCP."""
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('prepare_rs00', ROOT / 'ops/prepare_rs00.py')
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


def test_wrong_source_rejected_before_ocp_or_output(tmp_path):
    source, notice = tmp_path / 'bad.step', tmp_path / 'LICENSE'
    source.write_bytes(b'wrong')
    notice.write_bytes(b'wrong')
    with pytest.raises(ValueError, match='hash'):
        prep.prepare(source, notice, tmp_path / 'out')
    assert not (tmp_path / 'out').exists()
    for digest in (prep.STEP_SHA, prep.LICENSE_SHA, prep.FINGERPRINT):
        with pytest.raises(ValueError, match='hash'):
            prep.check_hash(b'altered', digest)


@pytest.mark.parametrize('names', [[], ['RS00-L2'], ['RS00-L1', 'RS00-L1'], ['EL05_L5']])
def test_selector_missing_neighbor_or_ambiguous(names):
    with pytest.raises(ValueError, match='exactly one'):
        prep.select([(name, object()) for name in names])


def test_selector_order_independent():
    shape = object()
    for pairs in ([('other', None), ('RS00-L1', shape)], [('RS00-L1', shape), ('other', None)]):
        assert prep.select(pairs) is shape


def sample_stl(scale=1, offset=0):
    lo, hi = prep.BOUNDS_MM[:3] / 1000, prep.BOUNDS_MM[3:] / 1000
    pts = (np.array([lo, hi, [lo[0], hi[1], lo[2]]]) + offset) * scale
    return b'\0' * 80 + struct.pack('<I', 1) + struct.pack('<12fH', 0, 0, 1, *pts.flatten(), 0)


@pytest.mark.parametrize('data', [sample_stl(1000), sample_stl(.001), sample_stl(offset=.1)])
def test_units_and_original_placement(data):
    with pytest.raises(ValueError, match='units or original placement'):
        prep.mesh_metrics(data)


def test_truncation_and_nonfinite():
    with pytest.raises(ValueError, match='size'):
        prep.mesh_metrics(sample_stl()[:-1])
    data = bytearray(sample_stl())
    struct.pack_into('<f', data, 96, float('nan'))
    with pytest.raises(ValueError, match='nonfinite'):
        prep.mesh_metrics(data)


def test_real_preparation_reproducibility_and_tampering(tmp_path):
    source, python = os.environ.get('RS00_INPUT'), os.environ.get('RS00_PYTHON')
    if not source or not python:
        pytest.skip('set RS00_INPUT and RS00_PYTHON for real-source integration')
    source = Path(source)
    out = tmp_path / 'runs'
    subprocess.run([python, str(ROOT / 'ops/prepare_rs00.py'), '--step', str(source / 'a3-CAD.step'),
                    '--license', str(source / 'edulite-LICENSE'), '--output', str(out), '--test'], check=True)
    package = out / 'a'
    result = prep.verify_closure(package)
    assert result['triangles'] == 179278 and result['zero_area_triangles_float32'] == 32
    manifest = json.loads((package / 'preparation.json').read_bytes())
    assert manifest['selector']['counts'] == [1, 6, 297]
    assert manifest['placement']['shape_location_matrix_mm'] == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]
    assert manifest['converter']['sha256'] == prep.sha((ROOT / 'ops/prepare_rs00.py').read_bytes())
    # A real, correctly hashed STEP must still reject an unexpected shape fingerprint.
    rejected = tmp_path / 'rejected'
    code = ('import runpy; from pathlib import Path; '
            f'm=runpy.run_path({str(ROOT / "ops/prepare_rs00.py")!r}); '
            'm["prepare"].__globals__["FINGERPRINT"]="0"*64; '
            f'm["prepare"](Path({str(source / "a3-CAD.step")!r}), '
            f'Path({str(source / "edulite-LICENSE")!r}),Path({str(rejected)!r}))')
    failed = subprocess.run([python, '-c', code], capture_output=True, text=True)
    assert failed.returncode and 'hash mismatch' in failed.stderr and not rejected.exists()
    original = (package / 'rs00.urdf').read_text()
    for altered in (original.replace('rs00.stl', '../outside.stl'),
                    original.replace('scale="1 1 1"', 'scale="0.001 0.001 0.001"')):
        (package / 'rs00.urdf').write_text(altered)
        manifest['outputs']['rs00.urdf'] = prep.sha(altered.encode())
        (package / 'preparation.json').write_bytes(prep.encoded(manifest))
        with pytest.raises(ValueError, match='URDF/units/closure'):
            prep.verify_closure(package)


def test_candidate_pinned_closure_notices_and_static_import():
    from catalog import CATALOG
    from gri_models.importers import urdf
    from gri_models.policy import modes
    entries = [e for e in CATALOG if e['gri'] == 'robstride-00']
    assert len(entries) == 1
    entry = entries[0]
    assert entry['src'] == ('git:https://github.com/global-robot-index/robot-models@'
                            '4841d492771d551ad721ea1221779d37445d0dc1:'
                            'review/robstride-00/sources/prepared/rs00.urdf')
    assert entry['origin'] == 'gri' and entry['license'] == 'MIT AND Apache-2.0'
    package = ROOT / 'review/robstride-00/sources/prepared'
    assert prep.verify_closure(package)['zero_area_triangles_float32'] == 32
    manifest = json.loads((package / 'preparation.json').read_bytes())
    assert manifest['converter']['sha256'] == prep.sha((ROOT / 'ops/prepare_rs00.py').read_bytes())
    for path in entry['license_file']:
        assert (ROOT / path).is_file()
    ir = urdf.load(package / 'rs00.urdf')
    assert len(ir.bodies) == 1 and not ir.joints
    piece = ir.bodies[0].pieces[0]
    assert len(piece.f) == 179278
    triangles = piece.v[piece.f]
    area = np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0],
                                   triangles[:, 2] - triangles[:, 0]), axis=1)
    assert np.count_nonzero(area == 0) == 32
    assert np.allclose(np.r_[piece.v.min(0), piece.v.max(0)] * 1000, prep.BOUNDS_MM, atol=.025)
    assert entry['opts']['explode'] == 0 and entry['opts']['motion'] == r'(?!)'
    assert not entry['opts']['internals']
    assert [m for m in modes(3, 1, 0, False) if m != 'explode'] == ['orbit']
    assert {r['pdf_page'] for r in entry['ref_images'] if r.get('pdf_full_page')} == {0, 7}
    assert len([r for r in entry['ref_images'] if r.get('url')]) == 2
