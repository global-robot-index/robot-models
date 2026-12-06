"""Check a bijective triangle correspondence after documented units/display placement."""
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
from scipy.spatial import cKDTree
from gri_models.review import evidence, state

ROOT = Path(__file__).resolve().parents[2]
KEY = 'hebi-robotics-r-series-actuator'
SOURCE_SHA = '64afb7a1f6c51b80a62dfd8614dd9df1279ed8fb9e6530bc8737a0204c47b8ea'
TOLERANCE_M = 1e-7

if __name__ == '__main__':
    packet, package = ROOT / 'review' / KEY, ROOT / 'robots' / KEY
    data = (packet / 'sources' / 'prepared' / 'R8.stl').read_bytes()
    assert hashlib.sha256(data).hexdigest() == SOURCE_SHA
    dtype = np.dtype([('normal', '<f4', (3,)), ('v', '<f4', (3, 3)), ('attr', '<u2')])
    raw = np.frombuffer(data, dtype=dtype, offset=84)['v'].astype(float)
    # Toolkit z-up -> y-up and horizontal centring. No fitted alignment.
    source = raw[:, :, [0, 2, 1]] * .001
    source[:, :, 2] *= -1
    source[:, :, 0] += .039
    model = package / 'model.glb'
    manifest = json.loads((package / 'manifest.json').read_text())
    scratch = Path('/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode')
    with tempfile.TemporaryDirectory(prefix='hebi-r8-correspondence-', dir=scratch) as tmp:
        dump = Path(tmp)
        check = evidence.viewer_check(model, manifest, dump)
        assert all(c['ok'] for c in check['checks'] if c['level'] == 'block')
        vertices, colours, pieces = evidence.load_dump(dump)
    delivered = vertices.reshape(-1, 3, 3)
    assert len(source) == len(delivered) == 35912
    distances, indices = cKDTree(delivered.mean(1)).query(source.mean(1))
    assert len(np.unique(indices)) == len(source), 'not a one-to-one triangle match'
    aligned = delivered[indices]
    corner_distances = np.linalg.norm(source[:, :, None, :] - aligned[:, None, :, :], axis=3)
    forward = corner_distances.min(2)
    reverse = corner_distances.min(1)
    maximum = max(float(forward.max()), float(reverse.max()))
    assert maximum <= TOLERANCE_M, 'triangle corner mismatch'
    assert np.isfinite(colours).all() and len(pieces) == 1
    result = dict(
        purpose='Production-side source preservation check, not independent visual/evidence approval',
        version=state.version(KEY), source_sha256=SOURCE_SHA,
        glb_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
        source_triangles=len(source), delivered_triangles=len(delivered),
        bijective_triangle_correspondence=True, missing_triangles=0, extra_triangles=0,
        max_centroid_distance_m=float(distances.max()), max_corner_distance_m=maximum,
        tolerance_m=TOLERANCE_M,
        source_to_display='[x_mm*0.001+0.039, z_mm*0.001, -y_mm*0.001]; no fitted alignment',
        colour_bytes=np.unique(colours, axis=0).tolist(),
        bounds_m=[vertices.min(0).tolist(), vertices.max(0).tolist()],
        method='Unique nearest centroid assignment followed by bidirectional three-corner-set comparison '
               'for every triangle; ignores winding and ordering, preserves triangle multiplicity.',
        limitations='Does not establish physical-product completeness, exact revision, normals or manufacturing fit. '
                    'Visible simplified mounting patterns originate in the retained supplier mesh.')
    (packet / 'delivery-preservation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
