"""Read the native rest pose of a SimReady arm with per-link visual meshes."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdShade

from ..ir import Body, Joint, Piece, RobotIR


def _piece(prim, xforms):
    mesh = UsdGeom.Mesh(prim)
    counts = np.asarray(mesh.GetFaceVertexCountsAttr().Get())
    if not len(counts) or not np.all(counts == 3) or mesh.GetHoleIndicesAttr().Get():
        raise ValueError(f'Expected a triangulated visual: {prim.GetPath()}')
    faces = np.asarray(mesh.GetFaceVertexIndicesAttr().Get(), dtype=np.int64).reshape(-1, 3)
    points = np.asarray(mesh.GetPointsAttr().Get(), dtype=float)
    if len(faces) != len(counts) or faces.min() < 0 or faces.max() >= len(points):
        raise ValueError(f'Invalid mesh indices: {prim.GetPath()}')
    # Gf matrices multiply row vectors. The authored scale is already in the assembled transform.
    transform = np.asarray(xforms.GetLocalToWorldTransform(prim))
    world = points @ transform[:3, :3] + transform[3, :3]
    if (np.linalg.det(transform[:3, :3]) < 0) != (mesh.GetOrientationAttr().Get() == 'leftHanded'):
        faces = faces[:, ::-1].copy()
    material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
    diffuse, = [a.Get() for shader in material.GetPrim().GetChildren()
                if (a := shader.GetAttribute('inputs:diffuseColor')) and a.HasValue()]
    return Piece(world, faces, np.array([*diffuse, 1.], dtype=float))


def load(path: Path) -> RobotIR:
    stage = Usd.Stage.Open(str(path))
    if UsdGeom.GetStageUpAxis(stage) != 'Z' or UsdGeom.GetStageMetersPerUnit(stage) != 1:
        raise ValueError('Expected a Z-up stage authored in metres')
    package = path.parent.parent.resolve()
    if any(layer.realPath and package not in Path(layer.realPath).resolve().parents
           for layer in stage.GetUsedLayers()):
        raise ValueError('External USD layer in SimReady package')
    root = stage.GetDefaultPrim()
    xforms = UsdGeom.XformCache()
    links = {}
    for prim in root.GetChildren():
        if prim.GetChild('visuals'):
            name = prim.GetName()
            origin = xforms.GetLocalToWorldTransform(prim).ExtractTranslation()
            links[prim.GetPath()] = Body(name, name, None, np.array(origin))
    for prim in Usd.PrimRange.Stage(stage, Usd.TraverseInstanceProxies()):
        if not prim.IsA(UsdGeom.Mesh):
            continue
        image = UsdGeom.Imageable(prim)
        if image.ComputePurpose() in ('guide', 'proxy') or image.ComputeVisibility() == 'invisible':
            continue
        link, = [body for p, body in links.items() if prim.GetPath().HasPrefix(p.AppendChild('visuals'))]
        link.pieces.append(_piece(prim, xforms))
    # Empty fixed coordinate frames (world, base, tool0, flange) have no physical geometry.
    # Every endpoint of an actuated joint must still resolve to a visible link below.
    links = {p: body for p, body in links.items() if body.pieces}
    joints = []
    for prim in stage.Traverse():
        if not prim.IsA(UsdPhysics.RevoluteJoint):
            continue
        j = UsdPhysics.RevoluteJoint(prim)
        parent, = j.GetBody0Rel().GetTargets()
        child, = j.GetBody1Rel().GetTargets()
        if links[child].parent is not None:
            raise ValueError('Expected a single parent per link')
        links[child].parent = links[parent].key
        matrix = xforms.GetLocalToWorldTransform(stage.GetPrimAtPath(child))
        origin = matrix.Transform(Gf.Vec3d(j.GetLocalPos1Attr().Get()))
        parent_matrix = xforms.GetLocalToWorldTransform(stage.GetPrimAtPath(parent))
        pivot = parent_matrix.Transform(Gf.Vec3d(j.GetLocalPos0Attr().Get()))
        if (pivot - origin).GetLength() > 1e-6:
            raise ValueError(f'Inconsistent parent and child pivot: {prim.GetPath()}')
        rotation = Gf.Rotation(Gf.Quatd(j.GetLocalRot1Attr().Get()))
        axis = Gf.Vec3d.Axis('XYZ'.index(j.GetAxisAttr().Get()))
        direction = matrix.TransformDir(rotation.TransformDir(axis)).GetNormalized()
        limits = tuple(np.radians([j.GetLowerLimitAttr().Get(), j.GetUpperLimitAttr().Get()]))
        joints.append(Joint(prim.GetName(), 'revolute', links[parent].key, links[child].key,
                            np.array(origin), np.array(direction), limits))
    if not joints or len(links) != len(joints) + 1:
        raise ValueError('Incomplete SimReady arm or missing visual meshes')
    by_key = {body.key: body for body in links.values()}
    for body in links.values():
        seen = set()
        while body.parent is not None:
            if body.key in seen:
                raise ValueError('Expected an open kinematic chain')
            seen.add(body.key)
            body = by_key[body.parent]
    notes = [f'OpenUSD default pose: {len(links)} links, {len(joints)} revolute joints. '
             'Native transforms, visible triangles and material diffuse colours only; '
             'no collision guides, textures or simulation.']
    return RobotIR(list(links.values()), joints, source_format='usd', notes=notes)
