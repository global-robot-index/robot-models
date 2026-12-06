"""Prepare one intact supplier STEP product as standard URDF/STL (no runtime importer).

Use the isolated, pinned OCP environment; see docs/el05-preparation.md.
Imports of OCP are deliberately confined to preparation, not ordinary toolkit tests.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

REPO = 'https://github.com/RobStride/EDULITE_A3'
PIN = '088b166cf08ec110c1d6c3af42f0a73468b847cb'
STEP_PATH = 'hardware/step/Edulite_A3.step'
STEP_SHA = '1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972'
LICENSE_SHA = '28b230c6ce4c5b518321781b9e673b71badea6552f5e90c588126d28bf897994'
FINGERPRINT = '09e3d11f0c6f58170a7d4509fcb4b3f10c04ab84e554d43e49512fe05ade306c'
MESH_SHA = 'c2d2a37c013ef1a31e9230d15a4e521da75dba21dd31c12101988a0f9a1e3839'
NAME = 'EL05_L5'
BOUNDS_MM = np.array([-76.20000010014829, -23.000000100197248, 168.9999998984003,
                      -30.1999998995897, 23.000000100148355, 216.00000010743298])
RECORD = np.dtype([('normal', '<f4', (3,)), ('v', '<f4', (3, 3)), ('attr', '<u2')])
URDF = ('<robot name="robstride-edulite-05"><link name="EL05_L5"><visual>'
        '<origin xyz="0 0 0" rpy="0 0 0"/><geometry>'
        '<mesh filename="el05.stl" scale="1 1 1"/></geometry></visual></link></robot>\n')
OUTPUTS = ('el05.stl', 'el05.urdf', 'LICENSE', 'preparation.json')


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity_bytes(value) -> bytes:
    # This canonical form preserves the audited scratch fingerprint.
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def require(condition, message: str):
    if not condition:
        raise ValueError(message)


def check_hash(data: bytes, expected: str):
    require(sha(data) == expected, 'source/output hash mismatch')


def select(named, name: str = NAME):
    matches = [shape for label, shape in named if label == name]
    require(len(matches) == 1, 'component selector must have exactly one match')
    return matches[0]


def mesh_metrics(data: bytes) -> dict:
    require(len(data) >= 84, 'truncated STL')
    count = struct.unpack_from('<I', data, 80)[0]
    require(len(data) == 84 + 50 * count and count > 0, 'invalid STL size')
    records = np.frombuffer(data, dtype=RECORD, offset=84)
    triangles = records['v'].astype(float)
    require(np.isfinite(triangles).all() and np.isfinite(records['normal']).all(), 'nonfinite STL')
    vertices = triangles.reshape(-1, 3) * 1000
    bounds = np.r_[vertices.min(axis=0), vertices.max(axis=0)]
    require(np.max(np.abs(bounds - BOUNDS_MM)) < 0.025, 'units or original placement changed')
    area = np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0],
                                   triangles[:, 2] - triangles[:, 0]), axis=1)
    return {'triangles': count, 'bounds_mm': bounds.tolist(),
            'extent_mm': (bounds[3:] - bounds[:3]).tolist(),
            'zero_area_triangles_float32': int(np.count_nonzero(area == 0))}


def verify_closure(folder: Path) -> dict:
    manifest = json.loads((folder / 'preparation.json').read_bytes())
    require(manifest['supplier'] == {
        'repository': REPO, 'commit': PIN, 'file': STEP_PATH, 'sha256': STEP_SHA,
        'bytes': 28837491, 'license_file': 'LICENSE', 'license_sha256': LICENSE_SHA,
    }, 'supplier provenance differs')
    require(manifest['units'] == {'source': 'm', 'ocp': 'mm', 'mesh': 'm', 'export_scale': 0.001},
            'units declaration differs')
    require(set(manifest['outputs']) == {'el05.stl', 'el05.urdf', 'LICENSE'}, 'unexpected dependencies')
    for name, digest in manifest['outputs'].items():
        check_hash((folder / name).read_bytes(), digest)
    check_hash((folder / 'LICENSE').read_bytes(), LICENSE_SHA)
    check_hash((folder / 'el05.stl').read_bytes(), MESH_SHA)
    tree = ET.parse(folder / 'el05.urdf')
    require(ET.tostring(tree.getroot()) == ET.tostring(ET.fromstring(URDF)), 'URDF/units/closure changed')
    result = mesh_metrics((folder / 'el05.stl').read_bytes())
    require(result == manifest['mesh'], 'mesh metrics differ')
    require(manifest['selector']['fingerprint_sha256'] == FINGERPRINT
            and manifest['selector']['name'] == NAME
            and manifest['selector']['counts'] == [1, 6, 647], 'wrong selector')
    return result


def prepare(step: Path, license_file: Path, output: Path) -> dict:
    # Validate before parsing or creating output. No repair, cutting, recentering or welding.
    check_hash(step.read_bytes(), STEP_SHA)
    notice = license_file.read_bytes()
    check_hash(notice, LICENSE_SHA)
    require(importlib.metadata.version('cadquery-ocp') == '8.0.1.1.0', 'unsupported OCP version')
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.collections import Sequence_TDF_Label
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopAbs import TopAbs_FACE, TopAbs_VERTEX, TopAbs_REVERSED, TopAbs_SOLID, TopAbs_SHELL
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopLoc import TopLoc_Location
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepBndLib import BRepBndLib
    from OCP.Bnd import Bnd_Box
    from OCP.IFSelect import IFSelect_RetDone

    def iterate(shape, kind):
        iterator = TopExp_Explorer(shape, kind)
        while iterator.More():
            yield iterator.Current()
            iterator.Next()

    def identity(shape):
        vertices = sorted(set(tuple(round(v, 6) for v in BRep_Tool.Pnt_s(TopoDS.Vertex(s)).Coord())
                              for s in iterate(shape, TopAbs_VERTEX)))
        faces = []
        for face in iterate(shape, TopAbs_FACE):
            props = GProp_GProps()
            BRepGProp.SurfaceProperties_s(face, props)
            faces.append([round(props.Mass(), 6), *[round(v, 6) for v in props.CentreOfMass().Coord()]])
        volume = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape, volume)
        return {'vertices_mm_1e-6': vertices, 'face_area_centroid': sorted(faces),
                'counts': [sum(1 for _ in iterate(shape, kind))
                           for kind in (TopAbs_SOLID, TopAbs_SHELL, TopAbs_FACE)],
                'volume_mm3': round(volume.Mass(), 6)}

    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    doc = TDocStd_Document(TCollection_ExtendedString('EL05 preparation'))
    require(reader.ReadFile(str(step)) == IFSelect_RetDone, 'STEP read failed')
    reader.Reader().SetSystemLengthUnit(1.0)  # OCCT system length = millimetres, not STEP source metres
    require(reader.Transfer(doc), 'STEP transfer failed')
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    labels = Sequence_TDF_Label()
    tool.GetFreeShapes(labels)
    named = []
    for i in range(1, labels.Length() + 1):
        label, attr = labels.Value(i), TDataStd_Name()
        if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
            named.append((attr.Get().ToExtString(), tool.GetShape_s(label)))
    shape = select(named)
    require(BRepCheck_Analyzer(shape).IsValid(), 'selected product invalid')
    before = identity(shape)
    check_hash(identity_bytes(before), FINGERPRINT)
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box, False, False)
    bounds = [*box.CornerMin().Coord(), *box.CornerMax().Coord()]
    require(np.allclose(bounds, BOUNDS_MM, atol=1e-6, rtol=0), 'source bounds changed')
    location = shape.Location().Transformation()
    matrix = [[location.Value(i, j) for j in range(1, 5)] for i in range(1, 4)]
    mesher = BRepMesh_IncrementalMesh(shape, 0.02, False, 0.1, False)
    require(mesher.IsDone(), 'tessellation failed')
    triangles, face_counts = [], []
    for s in iterate(shape, TopAbs_FACE):
        face, loc = TopoDS.Face(s), TopLoc_Location()
        triangulation = BRep_Tool.Triangulation_s(face, loc)
        require(triangulation is not None and triangulation.NbTriangles() > 0, 'unmeshed face')
        face_counts.append(triangulation.NbTriangles())
        for j in range(1, triangulation.NbTriangles() + 1):
            ids = list(triangulation.Triangle(j).Get())
            if face.Orientation() == TopAbs_REVERSED:
                ids[1], ids[2] = ids[2], ids[1]
            points = [tuple(float(v) * 0.001 for v in
                            triangulation.Node(k).Transformed(loc.Transformation()).Coord()) for k in ids]
            start = min(range(3), key=lambda k: points[k])
            triangles.append(tuple(points[start:] + points[:start]))  # cyclic order preserves winding
    triangles.sort()
    array = np.asarray(triangles)
    require(np.isfinite(array).all() and len(face_counts) == 647, 'missing or nonfinite geometry')
    normals = np.cross(array[:, 1] - array[:, 0], array[:, 2] - array[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    require(np.count_nonzero(lengths == 0) == 4, 'unexpected degenerate count; hold')
    normals[lengths > 0] /= lengths[lengths > 0, None]
    data = bytearray(b'GRI EL05_L5 metres intact'.ljust(80, b'\0'))
    data.extend(struct.pack('<I', len(triangles)))
    for normal, triangle in zip(normals, array):
        data.extend(struct.pack('<12fH', *normal, *triangle.flatten(), 0))
    check_hash(data, MESH_SHA)
    check_hash(identity_bytes(identity(shape)), FINGERPRINT)  # tessellation did not change BREP
    files = {'el05.stl': bytes(data), 'el05.urdf': URDF.encode(), 'LICENSE': notice}
    manifest = {
        'schema': 'gri-el05-preparation/1',
        'prepared_by': 'Global Robot Index; supplier geometry by RobStride',
        'supplier': {'repository': REPO, 'commit': PIN, 'file': STEP_PATH, 'sha256': STEP_SHA,
                     'bytes': step.stat().st_size, 'license_file': 'LICENSE', 'license_sha256': LICENSE_SHA},
        'selector': {'name': NAME, 'fingerprint_sha256': FINGERPRINT,
                     'algorithm': 'SHA256 of sorted vertices (mm, 6 decimals), sorted face area/centroid, '
                                  'solid/shell/face counts and volume; canonical JSON; OCP version pinned',
                     'counts': before['counts'], 'volume_mm3': before['volume_mm3']},
        'units': {'source': 'm', 'ocp': 'mm', 'mesh': 'm', 'export_scale': 0.001},
        'placement': {'shape_location_matrix_mm': matrix, 'bounds_mm': bounds,
                      'policy': 'Original world coordinates; face locations applied once; URDF identity; no centering'},
        'tessellation': {'absolute_deflection_mm': 0.02, 'angular_deflection_rad': 0.1,
                         'relative': False, 'parallel': False, 'faces': len(face_counts),
                         'triangles_per_face_sorted': sorted(face_counts), 'zero_area_triangles_retained': 4},
        'converter': {'file': 'ops/prepare_el05.py', 'sha256': sha(Path(__file__).read_bytes()),
                      'cadquery-ocp': importlib.metadata.version('cadquery-ocp'),
                      'python': platform.python_version(), 'numpy': np.__version__},
        'mesh': mesh_metrics(data),
        'limitations': 'Supplier simplified single solid; hardware revision unmarked. 93.2056% source-vertex '
                      'alignment is not exact surface equivalence. No colours, physical properties or articulation inferred.',
        'outputs': {name: sha(value) for name, value in files.items()},
    }
    # Output folder must be dedicated; no accidental overwrite of evidence or source files.
    require(not output.exists() or not any(output.iterdir()), 'output must be empty')
    output.mkdir(parents=True, exist_ok=True)
    for name, value in files.items():
        (output / name).write_bytes(value)
    (output / 'preparation.json').write_bytes(encoded(manifest))
    verify_closure(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step', type=Path, required=True)
    parser.add_argument('--license', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--test', action='store_true', help='two independent-process preparations and byte comparison')
    args = parser.parse_args()
    if not args.test:
        result = prepare(args.step, args.license, args.output)
        print(json.dumps(result['mesh']))
        return
    require(not args.output.exists(), 'test output must be new')
    for name in ('a', 'b'):
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--step', str(args.step.resolve()),
                        '--license', str(args.license.resolve()), '--output', str(args.output / name)], check=True)
    for name in OUTPUTS:
        require((args.output / 'a' / name).read_bytes() == (args.output / 'b' / name).read_bytes(),
                f'nonreproducible {name}')
    result = {'independent_process_bytes_equal': True, 'mesh': verify_closure(args.output / 'a'),
              'outputs': {name: sha((args.output / 'a' / name).read_bytes()) for name in OUTPUTS}}
    (args.output / 'test.json').write_bytes(encoded(result))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
