"""Split physically separate shells out of one link mesh.

Some descriptions model a rigid assembly as a single mesh (e.g. Fourier N1: the head shell is part of
the torso_link mesh, with no neck joint). When the shell is a separate connected component in the
source mesh, it can become its own component node without inventing a boundary: the rule selects
whole connected components that lie above a height in the link frame. The new node is a fixed child
of the link, so it moves with it.

    opts['split'] = [{'body': 'torso_link', 'name': 'head shell', 'part': 'head', 'above': 0.055}]

When two real parts were exported as one connected mesh (Unitree G1 23-DoF: forearm and rubber hand),
`beyond` cuts along the axis of the joint that drives the link instead (see _cut).
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import trimesh

from ..ir import Body, Piece, RobotIR

UP = {'z': 2, 'y': 1}


def split(ir: RobotIR, rules: list[dict]) -> dict[str, str]:
    """Apply rules in place. Returns {regex of the new body name: part} for the segmentation."""
    overrides: dict[str, str] = {}
    ax = UP[ir.up]
    for r in rules or []:
        b = next((x for x in ir.bodies if x.name == r['body']), None)
        if b is None:
            raise KeyError(f"split: no body named {r['body']!r}")
        keep, moved = [], []
        if 'beyond' in r:
            how = _cut(ir, b, r['beyond'], keep, moved)
        else:
            how = f"connected components above {r['above']} m in the link frame"
            for p in b.pieces:
                mesh = trimesh.Trimesh(p.v, p.f, process=True)
                for c in mesh.split(only_watertight=False):
                    piece = Piece(np.asarray(c.vertices, float), np.asarray(c.faces, np.int64), p.rgba)
                    (moved if c.vertices[:, ax].min() - b.origin[ax] > r['above'] else keep).append(piece)
        if not moved or not keep:
            raise ValueError(f"split: rule {r} does not divide {r['body']!r}")
        b.pieces = keep
        name = f"{b.name} ({r['name']})"
        centre = np.concatenate([p.v for p in moved]).mean(0)
        ir.bodies.insert(ir.bodies.index(b) + 1, Body(key=f'{b.key}_{len(overrides)}s', name=name, parent=b.key,
                                                     origin=centre, pieces=moved))
        ir.notes.append(f"split {len(moved)} piece(s) of {b.name} into '{name}' ({how})" + (f": {r['why']}" if r.get('why') else ''))
        overrides['^' + name.replace('(', r'\(').replace(')', r'\)') + '$'] = r['part']
    return overrides


def _cut(ir: RobotIR, b: Body, beyond: float, keep: list, moved: list) -> str:
    """Partition the link's triangles at a plane across the axis of the joint that drives the link,
    `beyond` metres from the joint origin. No vertex is created or moved: whole triangles go to one
    side, by centroid. Used only when the source models two real parts as one mesh and the boundary
    is documented (the rule must say why)."""
    j = next((x for x in ir.joints if x.child == b.key and x.axis is not None), None)
    if j is None:
        raise KeyError(f'split: no joint drives {b.name!r}, so there is no axis to cut along')
    axis = np.asarray(j.axis, float)
    axis /= np.linalg.norm(axis)
    o = np.asarray(j.origin, float)
    for p in b.pieces:
        t = (p.v[p.f].mean(1) - o) @ axis
        for sel, dst in ((t <= beyond, keep), (t > beyond, moved)):
            f = p.f[sel]
            if len(f):
                used, inv = np.unique(f, return_inverse=True)
                dst.append(Piece(p.v[used], inv.reshape(-1, 3).astype(np.int64), p.rgba))
    return f'triangles beyond {beyond} m along the axis of {j.name}'


def shared_visual(ir: RobotIR, pair: dict) -> None:
    """Collapse two successive links whose visual geometry is identical into one rendered copy.

    Some descriptions (Epson SCARA: j3_link and j4_link) give two successive links exactly the
    same visual geometry in the same world position, so rendering both draws one surface twice.
    The opt-in names the two links; GRI verifies that the child is a direct kinematic child of the
    parent and that both carry nonempty geometry that matches exactly in the shared world space
    (same pieces, same faces and colours, in the same order). It then clears only the parent's
    pieces, so the child's copy is the single rendered one: both links, the joint between them and
    the child's downstream joints stay in the model, so the motion graph is unchanged.

        opts['shared_visual'] = {'parent': 'j3_link', 'child': 'j4_link'}
    """
    if not isinstance(pair, dict) or set(pair) != {'parent', 'child'}:
        raise ValueError('shared_visual: requires exactly {"parent": link-name, "child": link-name}')
    p = next((b for b in ir.bodies if b.name == pair['parent']), None)
    c = next((b for b in ir.bodies if b.name == pair['child']), None)
    if p is None:
        raise ValueError(f"shared_visual: no body named {pair['parent']!r}")
    if c is None:
        raise ValueError(f"shared_visual: no body named {pair['child']!r}")
    if c.parent != p.key:
        raise ValueError(f"shared_visual: {c.name!r} is not a direct child of {p.name!r}")
    if not p.pieces or not c.pieces:
        raise ValueError(f"shared_visual: {p.name!r} and {c.name!r} must both carry nonempty geometry")
    if len(p.pieces) != len(c.pieces):
        raise ValueError(f"shared_visual: {p.name!r} has {len(p.pieces)} piece(s) but {c.name!r} has {len(c.pieces)}")
    for i, (a, b) in enumerate(zip(p.pieces, c.pieces), 1):
        exact = (a.v.shape == b.v.shape and np.array_equal(a.v, b.v)
                 and a.f.shape == b.f.shape and np.array_equal(a.f, b.f)
                 and np.array_equal(np.asarray(a.rgba, float), np.asarray(b.rgba, float)))
        if not exact:
            raise ValueError(f"shared_visual: {c.name!r} piece {i} does not exactly match {p.name!r} "
                             f'in world space (faces and colours, in the same order)')
    p.pieces = []
    ir.notes.append(f"shared_visual: {c.name} is a direct child of {p.name} and carries exactly the same "
                    f"geometry in the same world position; the pieces of {p.name} are cleared so the "
                    f"geometry is rendered once (from {c.name}), with both links and joints kept")


def repeated_component(ir: RobotIR, csv_path: Path, parent: str, child: str) -> None:
    """Remove a second export of the same CAD instance at a fixed end frame.

    The SolidWorks URDF export identifies the source instance separately from
    the frame. Require that identity, not just a pair of similar meshes. Keep
    the parent visual untouched and preserve both frames and the fixed joint.
    """
    with csv_path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    a, = (row for row in rows if row['Link Name'] == parent)
    b, = (row for row in rows if row['Link Name'] == child)
    instance = a['SW Components']
    if (not instance or ';' in instance or instance != b['SW Components']
            or b['Parent'] != parent or b['Joint Type'] != 'fixed'):
        raise ValueError('CAD export does not identify a single shared component at a fixed child')
    p, = (body for body in ir.bodies if body.name == parent)
    c, = (body for body in ir.bodies if body.name == child)
    joint, = (j for j in ir.joints if j.child == c.key)
    if (c.parent != p.key or joint.parent != p.key or joint.type != 'fixed'
            or any(body.parent == c.key for body in ir.bodies) or any(j.parent == c.key for j in ir.joints)):
        raise ValueError('repeated component must be on a fixed terminal frame')
    src, = p.pieces
    dup, = c.pieces
    if (not len(src.f) or src.f.shape != dup.f.shape or not np.array_equal(src.rgba, dup.rgba)):
        raise ValueError('repeated component faces or colours differ')
    # These two STL files use different origins. Check every ordered triangle
    # corner in world space against the exporter's rounded frame coordinates.
    error = np.linalg.norm(src.v[src.f] - dup.v[dup.f], axis=-1).max()
    if not np.isfinite(error) or error > 3e-6:
        raise ValueError('repeated component vertices disagree in world space')
    c.pieces = []
    ir.notes.append(f'{parent} and fixed frame {child} both reference {instance} in {csv_path.name}; '
                    f'rendered once on {parent} ({len(src.f)} triangles, max corner difference {error*1e6:.3f} µm).')


def colour_component(ir: RobotIR, rule: dict) -> None:
    """Apply a reference finish to one complete shell, keeping it on its original link."""
    body, = (b for b in ir.bodies if b.name == rule['body'])
    piece, = body.pieces
    mesh = trimesh.Trimesh(piece.v, piece.f, process=False)
    labels = trimesh.graph.connected_component_labels(mesh.face_adjacency, node_count=len(piece.f))
    # Identify the shell by its topology and both corners of its measured box.
    # Do not recolour neighbours, even when the CAD exporter reused vertices.
    matches = []
    for label in np.flatnonzero(np.bincount(labels) == rule['faces']):
        mask = labels == label
        v = piece.v[piece.f[mask]].reshape(-1, 3)
        if np.allclose([v.min(0), v.max(0)], rule['bounds_m'], atol=1e-6, rtol=0):
            matches.append(mask)
    if len(matches) != 1 or matches[0].all():
        raise ValueError('finish must identify one distinct source component')
    selected, = matches
    pieces = []
    for faces, rgba in ((piece.f[~selected], piece.rgba), (piece.f[selected], rule['rgba'])):
        indices, inverse = np.unique(faces, return_inverse=True)
        pieces.append(Piece(piece.v[indices], inverse.reshape(-1, 3), np.asarray(rgba, dtype=float)))
    body.pieces = pieces
    ir.notes.append(f"colours: {body.name}, {selected.sum()} original faces; {rule['why']}")


def remove_export_speck(ir: RobotIR, rule: dict) -> None:
    """Remove only a reviewed, isolated sub-millimetre export artifact, without remeshing."""
    body = ir.body(rule['body'])
    piece, = body.pieces
    centre = np.asarray(rule['centre_m'], dtype=float)
    near = np.linalg.norm(piece.v - centre, axis=1) < .0002
    counts = near[piece.f].sum(axis=1)
    if (not 0 < rule['faces'] < .01 * len(piece.f) or (counts == 3).sum() != rule['faces']
            or np.any((counts > 0) & (counts < 3))
            or np.min(np.linalg.norm(piece.v[~near] - centre, axis=1)) < .1):
        raise ValueError('export speck does not match the reviewed isolated geometry')
    indices, inverse = np.unique(piece.f[counts == 0], return_inverse=True)
    body.pieces = [Piece(piece.v[indices], inverse.reshape(-1, 3), piece.rgba)]
    ir.notes.append(f"Removed isolated export speck on {body.name}: {rule['faces']} faces near {centre.tolist()} m.")


def drop(ir: RobotIR, rules: list[dict]) -> None:
    """Remove stray surfaces that are not hardware (e.g. CAD construction planes exported with a camera
    mesh). A rule removes connected components with at most `max_faces` faces from one body and must
    say why; it refuses to remove more than 5 % of the body's faces (or 32 faces).

        opts['drop'] = [{'body': 'camera_link', 'max_faces': 8, 'why': 'two flat construction planes'}]
    """
    for r in rules or []:
        b = next((x for x in ir.bodies if x.name == r['body']), None)
        if b is None:
            raise KeyError(f"drop: no body named {r['body']!r}")
        keep, gone, total = [], 0, sum(len(p.f) for p in b.pieces)
        for p in b.pieces:
            for c in trimesh.Trimesh(p.v, p.f, process=True).split(only_watertight=False):
                if len(c.faces) <= r['max_faces']:
                    gone += len(c.faces)
                else:
                    keep.append(Piece(np.asarray(c.vertices, float), np.asarray(c.faces, np.int64), p.rgba))
        if not gone:
            raise ValueError(f"drop: nothing with <= {r['max_faces']} faces in {r['body']!r}")
        if gone > max(32, 0.05 * total):
            raise ValueError(f"drop: would remove {gone} of {total} faces of {r['body']!r}")
        b.pieces = keep
        ir.notes.append(f"removed {gone} faces of stray surfaces from {b.name} (components of <= {r['max_faces']} "
                        f"faces): {r['why']}")
