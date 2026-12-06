"""Isolated, pinned intact RS00-L1 STEP preparation; no runtime CAD dependency."""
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

PIN = '088b166cf08ec110c1d6c3af42f0a73468b847cb'
REPO = 'https://github.com/RobStride/EDULITE_A3'
STEP_PATH = 'hardware/step/Edulite_A3.step'
STEP_SHA = '1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972'
LICENSE_SHA = '28b230c6ce4c5b518321781b9e673b71badea6552f5e90c588126d28bf897994'
FINGERPRINT = '15f7b2d521ff8a7f513b7ac51484eb5dab6a35b2f4cf68bf3ff0180237360ba6'
MESH_SHA = '7b5d1fdbc2bbb8e2709d4017f5ed139df9ee912f67817c5a1e69c69fb14bdd38'
NAME = 'RS00-L1'
BOUNDS_MM = np.array([-27.857142957142862, -28.5000001, -51.000000100000086,
                      29.14285724285749, 28.50000010000035, 1.0000001000000194])
URDF = ('<robot name="robstride-00"><link name="RS00-L1"><visual>'
        '<origin xyz="0 0 0" rpy="0 0 0"/><geometry>'
        '<mesh filename="rs00.stl" scale="1 1 1"/></geometry></visual></link></robot>\n')
OUTPUTS = ('rs00.stl', 'rs00.urdf', 'LICENSE', 'preparation.json')
RECORD = np.dtype([('normal', '<f4', (3,)), ('v', '<f4', (3, 3)), ('attr', '<u2')])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def identity_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_hash(data, expected):
    require(sha(data) == expected, 'source/output hash mismatch')


def select(named):
    matches = [shape for name, shape in named if name == NAME]
    require(len(matches) == 1, 'component selector must have exactly one match')
    return matches[0]


def mesh_metrics(data):
    require(len(data) >= 84, 'truncated STL')
    n = struct.unpack_from('<I', data, 80)[0]
    require(n > 0 and len(data) == 84 + 50 * n, 'invalid STL size')
    records = np.frombuffer(data, dtype=RECORD, offset=84)
    triangles = records['v'].astype(float)
    require(np.isfinite(triangles).all() and np.isfinite(records['normal']).all(), 'nonfinite STL')
    vertices = triangles.reshape(-1, 3) * 1000
    bounds = np.r_[vertices.min(0), vertices.max(0)]
    require(np.max(np.abs(bounds - BOUNDS_MM)) < .025, 'units or original placement changed')
    areas = np.linalg.norm(np.cross(triangles[:, 1] - triangles[:, 0],
                                   triangles[:, 2] - triangles[:, 0]), axis=1)
    return dict(triangles=n, bounds_mm=bounds.tolist(), extent_mm=(bounds[3:] - bounds[:3]).tolist(),
                zero_area_triangles_float32=int(np.count_nonzero(areas == 0)))


def verify_closure(folder):
    m = json.loads((folder / 'preparation.json').read_bytes())
    require(m['supplier'] == dict(repository=REPO, commit=PIN, file=STEP_PATH, sha256=STEP_SHA,
                                  bytes=28837491, license_file='LICENSE', license_sha256=LICENSE_SHA),
            'supplier provenance differs')
    require(m['units'] == dict(source='m', ocp='mm', mesh='m', export_scale=.001), 'units declaration differs')
    require(set(m['outputs']) == {'rs00.stl', 'rs00.urdf', 'LICENSE'}, 'unexpected dependencies')
    for name, digest in m['outputs'].items():
        check_hash((folder / name).read_bytes(), digest)
    check_hash((folder / 'LICENSE').read_bytes(), LICENSE_SHA)
    check_hash((folder / 'rs00.stl').read_bytes(), MESH_SHA)
    require(ET.tostring(ET.parse(folder / 'rs00.urdf').getroot()) == ET.tostring(ET.fromstring(URDF)),
            'URDF/units/closure changed')
    require(m['selector']['name'] == NAME and m['selector']['fingerprint_sha256'] == FINGERPRINT
            and m['selector']['counts'] == [1, 6, 297], 'wrong selector')
    metrics = mesh_metrics((folder / 'rs00.stl').read_bytes())
    require(metrics == m['mesh'], 'mesh metrics differ')
    require(metrics['triangles'] == 179278 and metrics['zero_area_triangles_float32'] == 32,
            'unexpected triangle counts')
    return metrics


def prepare(step, license_file, output):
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
        e = TopExp_Explorer(shape, kind)
        while e.More():
            yield e.Current()
            e.Next()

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
        return {
            'vertices_mm_1e-6': vertices, 'face_area_centroid': sorted(faces),
            'counts': [sum(1 for _ in iterate(shape, kind)) for kind in (TopAbs_SOLID, TopAbs_SHELL, TopAbs_FACE)],
            'volume_mm3': round(volume.Mass(), 6)}

    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    doc = TDocStd_Document(TCollection_ExtendedString('RS00 preparation'))
    require(reader.ReadFile(str(step)) == IFSelect_RetDone, 'STEP read failed')
    reader.Reader().SetSystemLengthUnit(1.0)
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
    loc = shape.Location().Transformation()
    matrix = [[loc.Value(i, j) for j in range(1, 5)] for i in range(1, 4)]
    mesher = BRepMesh_IncrementalMesh(shape, .02, False, .1, False)
    require(mesher.IsDone(), 'tessellation failed')
    triangles, counts = [], []
    for s in iterate(shape, TopAbs_FACE):
        face, loc = TopoDS.Face(s), TopLoc_Location()
        t = BRep_Tool.Triangulation_s(face, loc)
        require(t is not None and t.NbTriangles() > 0, 'unmeshed face')
        counts.append(t.NbTriangles())
        for j in range(1, t.NbTriangles() + 1):
            ids = list(t.Triangle(j).Get())
            if face.Orientation() == TopAbs_REVERSED:
                ids[1], ids[2] = ids[2], ids[1]
            points = [tuple(float(v) * .001 for v in t.Node(k).Transformed(loc.Transformation()).Coord()) for k in ids]
            start = min(range(3), key=lambda k: points[k])
            triangles.append(tuple(points[start:] + points[:start]))
    array = np.asarray(sorted(triangles))
    require(np.isfinite(array).all() and len(counts) == 297, 'missing or nonfinite geometry')
    normals = np.cross(array[:, 1] - array[:, 0], array[:, 2] - array[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    require(np.count_nonzero(lengths == 0) == 32, 'unexpected degenerate count; hold')
    normals[lengths > 0] /= lengths[lengths > 0, None]
    data = bytearray(b'GRI RS00-L1 metres intact'.ljust(80, b'\0'))
    data.extend(struct.pack('<I', len(array)))
    for normal, triangle in zip(normals, array):
        data.extend(struct.pack('<12fH', *normal, *triangle.flatten(), 0))
    check_hash(data, MESH_SHA)
    check_hash(identity_bytes(identity(shape)), FINGERPRINT)
    files = {'rs00.stl': bytes(data), 'rs00.urdf': URDF.encode(), 'LICENSE': notice}
    manifest = dict(
        schema='gri-rs00-preparation/1', prepared_by='Global Robot Index; supplier geometry by RobStride',
        supplier=dict(repository=REPO, commit=PIN, file=STEP_PATH, sha256=STEP_SHA,
                      bytes=step.stat().st_size, license_file='LICENSE', license_sha256=LICENSE_SHA),
        selector=dict(name=NAME, fingerprint_sha256=FINGERPRINT, counts=before['counts'],
                      volume_mm3=before['volume_mm3'],
                      algorithm='Canonical compact sorted-key JSON: sorted vertices rounded to 1e-6mm, '
                                'sorted rounded face areas/centroids, counts and rounded volume; OCP pinned'),
        units=dict(source='m', ocp='mm', mesh='m', export_scale=.001),
        placement=dict(shape_location_matrix_mm=matrix, bounds_mm=bounds,
                       policy='Original world coordinates; face locations once; identity URDF; no centering'),
        tessellation=dict(absolute_deflection_mm=.02, angular_deflection_rad=.1, relative=False,
                          parallel=False, faces=len(counts), triangles_per_face_sorted=sorted(counts),
                          zero_area_triangles_retained=32),
        converter={'file': 'ops/prepare_rs00.py', 'sha256': sha(Path(__file__).read_bytes()),
                   'cadquery-ocp': importlib.metadata.version('cadquery-ocp'),
                   'python': platform.python_version(), 'numpy': np.__version__},
        mesh=mesh_metrics(data), outputs={name: sha(value) for name, value in files.items()},
        limitations='Supplier-simplified static exterior, revision unmarked. Shallow connector recesses without '
                    'socket/contact detail; simplified fasteners, threads, hole depths and internals. No exact '
                    'surface equivalence, manufacturing fit, protocol revision, colours or articulation inferred.')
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
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if not args.test:
        print(json.dumps(prepare(args.step, args.license, args.output)['mesh']))
        return
    require(not args.output.exists(), 'test output must be new')
    for name in ('a', 'b'):
        subprocess.run([sys.executable, str(Path(__file__).resolve()), '--step', str(args.step.resolve()),
                        '--license', str(args.license.resolve()), '--output', str(args.output / name)], check=True)
    for name in OUTPUTS:
        require((args.output / 'a' / name).read_bytes() == (args.output / 'b' / name).read_bytes(),
                f'nonreproducible {name}')
    result = dict(independent_process_bytes_equal=True, mesh=verify_closure(args.output / 'a'),
                  outputs={name: sha((args.output / 'a' / name).read_bytes()) for name in OUTPUTS})
    (args.output / 'test.json').write_bytes(encoded(result))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
