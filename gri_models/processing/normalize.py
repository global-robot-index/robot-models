"""Normalise a RobotIR: y-up, metres, centred on x/z, lowest point on y=0, one mesh per body."""
from __future__ import annotations

import numpy as np
import trimesh

from ..ir import RobotIR


def to_yup(v: np.ndarray, up: str) -> np.ndarray:
    if up == 'y':
        return v
    x, y, z = v[..., 0], v[..., 1], v[..., 2]
    if up == '-z':
        return np.stack([x, -z, y], axis=-1)
    if up == '-y':
        return np.stack([x, -y, -z], axis=-1)
    if up == 'x':
        return np.stack([-y, x, z], axis=-1)
    if up == '-x':
        return np.stack([y, -x, z], axis=-1)
    return np.stack([x, z, -y], axis=-1)  # z-up -> y-up (glTF)


def _rot_y(deg: float) -> np.ndarray:
    a = np.radians(deg)
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


def normalize(ir: RobotIR, upright: bool = False, yaw_deg: float = 0.0, scale: float = 1.0) -> dict:
    """Return {'meshes': {key: (v, f, rgba_u8)}, 'xpos': {key: origin}, 'joints': [...], 'size': (w, h, d)}.

    upright: stand the model on its main axis (hands: wrist down, fingers up).
    yaw_deg: turn the model so it faces the camera (+z) when the source faces another way.
    """
    meshes, xpos = {}, {}
    for b in ir.bodies:
        xpos[b.key] = to_yup(b.origin * scale, ir.up)
        if not b.pieces:
            continue
        vs, fs, cs, off = [], [], [], 0
        for p in b.pieces:
            vs.append(to_yup(p.v * scale, ir.up)); fs.append(p.f + off); off += len(p.v)
            cs.append(np.tile((np.clip(p.rgba, 0, 1) * 255).astype(np.uint8), (len(p.v), 1)))
        meshes[b.key] = (np.concatenate(vs), np.concatenate(fs), np.concatenate(cs))
    if not meshes:
        raise ValueError('model has no visual geometry')

    R = _rot_y(yaw_deg)
    if upright:
        parent = {b.key: b.parent for b in ir.bodies}
        def gdepth(k):
            n, p = 0, parent.get(k)
            while p is not None:
                if p in meshes: n += 1
                p = parent.get(p)
            return n
        cen = {k: v.mean(0) for k, (v, _, _) in meshes.items()}
        dep = {k: gdepth(k) for k in meshes}
        md = max(dep.values())
        roots = [k for k in meshes if dep[k] == 0]
        tips = [k for k in meshes if dep[k] >= md - 1]
        dvec = np.mean([cen[k] for k in tips], 0) - np.mean([cen[k] for k in roots], 0)
        if np.linalg.norm(dvec) > 1e-6:
            R = R @ trimesh.geometry.align_vectors(dvec, [0, 1, 0])[:3, :3]
    meshes = {k: (v @ R.T, f, c) for k, (v, f, c) in meshes.items()}
    xpos = {k: R @ x for k, x in xpos.items()}

    allv = np.concatenate([v for v, _, _ in meshes.values()])
    lo, hi = allv.min(0), allv.max(0)
    shift = np.array([-(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2])
    meshes = {k: (v + shift, f, c) for k, (v, f, c) in meshes.items()}
    xpos = {k: x + shift for k, x in xpos.items()}

    joints = []
    for j in ir.joints:
        if j.type in ('fixed', 'free'):
            continue
        joints.append({'name': j.name, 'type': j.type, 'parent': j.parent, 'child': j.child,
                       'origin': R @ to_yup(j.origin * scale, ir.up) + shift,
                       'axis': R @ to_yup(j.axis, ir.up),
                       'limit': list(j.limit) if j.limit else None,
                       'mimic': list(j.mimic) if j.mimic else None})
    size = hi - lo
    return {'meshes': meshes, 'xpos': xpos, 'joints': joints, 'size': (float(size[0]), float(size[1]), float(size[2]))}
