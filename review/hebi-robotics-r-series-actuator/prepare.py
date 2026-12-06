"""Fail-closed static wrapper preparation; supplier STL bytes are never changed."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

import numpy as np

PIN = '1e2d56fd2531be7c68c17e41a0a3ffae6d95a145'
REPO = 'https://github.com/HebiRobotics/hebi_description'
MESH_SHA = '64afb7a1f6c51b80a62dfd8614dd9df1279ed8fb9e6530bc8737a0204c47b8ea'
LICENSE_SHA = '59899c6091b540582ed617e8eeaac4919dc985ccfc35459ee9752b699be5205b'
RECORD = np.dtype([('normal', '<f4', (3,)), ('v', '<f4', (3, 3)), ('attr', '<u2')])
URDF = '''<robot name="hebi-r8-straight-connector">
  <link name="R8">
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry><mesh filename="R8.stl" scale="0.001 0.001 0.001"/></geometry>
      <material name="black"><color rgba="0.1 0.1 0.1 1"/></material>
    </visual>
  </link>
</robot>
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def metrics(data):
    require(sha(data) == MESH_SHA, 'supplier STL hash mismatch')
    n = struct.unpack_from('<I', data, 80)[0]
    require(n == 35912 and len(data) == 84 + n * 50, 'STL byte/triangle count mismatch')
    records = np.frombuffer(data, dtype=RECORD, offset=84)
    triangles = records['v'].astype(float)
    require(np.isfinite(triangles).all() and np.isfinite(records['normal']).all(), 'nonfinite STL')
    vertices = triangles.reshape(-1, 3)
    bounds = np.array([vertices.min(0), vertices.max(0)])
    require(np.allclose(bounds, [[-117, -39, 0], [39, 39, 51]], atol=1e-9, rtol=0),
            'units or original placement changed')
    areas = np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0],
                                    triangles[:, 2] - triangles[:, 0]), axis=1)
    require(not np.any(areas == 0), 'unexpected degenerate triangles')
    return dict(triangles=n, bytes=len(data), bounds_mm=bounds.tolist(),
                extents_mm=(bounds[1] - bounds[0]).tolist(), zero_area_triangles=0)


def supplier():
    return dict(repository=REPO, commit=PIN, file='meshes/R8.stl',
                sha256=MESH_SHA, license_file='LICENSE', license_sha256=LICENSE_SHA)


def verify(folder):
    record = json.loads((folder / 'preparation.json').read_bytes())
    require(record['supplier'] == supplier(), 'supplier provenance changed')
    require(record['outputs'] == {
        'R8.stl': MESH_SHA, 'LICENSE': LICENSE_SHA, 'r8.urdf': sha(URDF.encode())
    }, 'dependency declaration changed')
    require(record['units'] == {'source': 'mm', 'urdf_scale': .001, 'display': 'm'},
            'units declaration changed')
    for name, digest in record['outputs'].items():
        require(sha((folder / name).read_bytes()) == digest, f'{name} hash mismatch')
    root = ET.parse(folder / 'r8.urdf').getroot()
    require(ET.tostring(root) == ET.tostring(ET.fromstring(URDF)), 'URDF closure changed')
    require(len(root.findall('link')) == 1 and not root.findall('joint'), 'static whole mesh required')
    result = metrics((folder / 'R8.stl').read_bytes())
    require(record['mesh'] == result, 'mesh metrics changed')
    return result


def prepare(source, output):
    data = (source / 'R8.stl').read_bytes()
    mesh = metrics(data)
    notice = (source / 'hebi-description-LICENSE').read_bytes()
    require(sha(notice) == LICENSE_SHA, 'supplier licence hash mismatch')
    record = dict(
        supplier=supplier(),
        preparation='GRI one-link static URDF; supplier STL bytes preserved exactly. No cuts, '
                    'shell removal, geometry synthesis, joint animation or exploded view.',
        units=dict(source='mm', urdf_scale=.001, display='m'),
        source_material=dict(rgba=[.1, .1, .1, 1],
                             file='urdf/components/hebi.xacro', lines='25-28',
                             sha256='703eeff8a1d81c4ee6476a82044c4348a9eb66bdedf7e29a0bb428a51586b457'),
        scale_evidence=dict(file='urdf/components/actuator.xacro', lines='185-205',
                            sha256='ec128d105f94961cf261fc50118f9d18e8e951142a7631fcf3da3f88ebd6da58'),
        mesh=mesh,
        outputs={'R8.stl': MESH_SHA, 'r8.urdf': sha(URDF.encode()), 'LICENSE': LICENSE_SHA},
        wrapper_license='Apache-2.0; repository root LICENSE and NOTICE apply to GRI preparation.',
        limitations='R8 straight-connector member of R-Series, gear ratio unspecified. Static complete '
                    'supplier mesh, not all R-series sizes. No internal, machining-fit or full-surface-equivalence claim.')
    output.mkdir(parents=True, exist_ok=True)
    for name, contents in [('R8.stl', data), ('LICENSE', notice), ('r8.urdf', URDF.encode()),
                           ('preparation.json', (json.dumps(record, indent=2) + '\n').encode())]:
        target = output / name
        require(not target.exists() or target.read_bytes() == contents, f'refuse overwrite: {target}')
        target.write_bytes(contents)
    return verify(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--output', type=Path, default=Path(__file__).parent / 'sources' / 'prepared')
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    if not args.check_only and args.source is None:
        parser.error('--source is required unless --check-only')
    print(json.dumps(verify(args.output) if args.check_only else prepare(args.source, args.output), indent=2))
