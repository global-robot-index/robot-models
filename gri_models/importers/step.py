"""STEP (ISO 10303 AP203/214/242) importer: maker CAD assemblies -> RobotIR.

Open CASCADE (the `cascadio` package) tessellates the file. Every named solid of the assembly becomes
one Body with a name and no joints (a static view with parts). The importer only removes what a
visitor never sees or what is not hardware:

  * fasteners and pins (by name: screws, bolts, nuts, washers, dowel pins ...),
  * working envelopes and keep-out volumes (by name, or a body several times larger than the rest),
  * parts that are fully enclosed (no surface point has a free line of sight to the outside),
  * anything the catalog entry names in `drop` (regular expression on the part name, with a reason).

Each removal is written to RobotIR.notes, so the package and its review show what was left out.
Nothing is repaired, closed or moved.
"""
from __future__ import annotations

import hashlib
import re
import zipfile
from pathlib import Path

import numpy as np
import trimesh

from ..ir import Body, Piece, RobotIR
from .urdf import GREY

CACHE = Path(__file__).resolve().parents[2] / 'cache' / 'step'
STEP_EXT = ('.step', '.stp')

FASTENER = re.compile(
    r'(^|[^a-z])(screw|bolt|nut|washer|rivet|dowel|pin|circlip|retaining[ _-]?ring|o[ _-]?ring|stud|spacer|key|'
    r'gb[ _-]?t?[ _-]?\d+|din[ _-]?\d+|iso[ _-]?\d+|m\d{1,2}([x*×]\d+)?)([^a-z]|$)|螺钉|螺栓|螺母|垫圈|垫片|销|卡簧|挡圈|密封圈|铆钉|沉头|内六角',
    re.I)
ENVELOPE = re.compile(
    r'work[ _-]?(space|envelope|range|area|zone)|working[ _-]?(space|envelope|range|area|zone)|envelope|'
    r'reach[ _-]?(zone|sphere|range)|keep[ _-]?out|safety[ _-]?(zone|space)|danger[ _-]?zone|motion[ _-]?range|'
    r'工作(空间|范围|区域|包络)|运动范围|干涉区|包络|3dwork', re.I)


def fix_name(name: str) -> str:
    """Repair names stored in an old Chinese code page (GBK read as Latin-1/CP437)."""
    if not name or name.isascii():
        return name
    for enc in ('latin-1', 'cp437', 'cp1252'):
        try:
            fixed = name.encode(enc).decode('gbk')
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
        if any('一' <= c <= '鿿' for c in fixed):
            return fixed
    return name


def extract(path: str | Path, member: str | None = None) -> Path:
    """The STEP file itself; from a ZIP the named member, or its largest STEP file."""
    path = Path(path)
    if path.suffix.lower() != '.zip':
        return path
    with zipfile.ZipFile(path) as z:
        items = [i for i in z.infolist() if i.filename.lower().endswith(STEP_EXT)]
        if member:
            items = [i for i in items if i.filename == member or i.filename.endswith(member)]
        if not items:
            raise FileNotFoundError(f'no STEP file{" " + member if member else ""} in {path.name}')
        i = max(items, key=lambda x: x.file_size)
        out = CACHE / 'zip' / (hashlib.sha256(path.read_bytes()).hexdigest()[:16] + '-' + hashlib.sha256(i.filename.encode()).hexdigest()[:8] + '.step')
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            out.write_bytes(z.read(i))
        return out


def tessellate(step: Path, tol_linear: float = 0.2, tol_angular: float = 0.5) -> Path:
    """STEP -> GLB with Open CASCADE (metres, one primitive per part), cached by file hash."""
    import cascadio
    h = hashlib.sha256()
    with open(step, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    out = CACHE / f'{h.hexdigest()[:20]}-{tol_linear:g}-{tol_angular:g}.glb'
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        cascadio.step_to_glb(str(step), str(out), tol_linear, tol_angular, False, True, False, False, set(), True)
    return out


def _colour(gm) -> np.ndarray | None:
    mat = getattr(getattr(gm, 'visual', None), 'material', None)
    c = getattr(mat, 'baseColorFactor', None)
    if c is None:
        return None
    c = np.asarray(c, float)
    return c / 255.0 if c.max() > 1 else c


def exposed(parts: dict[str, trimesh.Trimesh], samples: int = 120, seed: int = 7) -> dict[str, float]:
    """Share of surface sample points with a free line of sight to the outside (ray casting).

    A point is exposed when, along its outward normal or one of 26 grid directions on that side, no
    surface of the assembly (its own part included) is hit. Parts with 0 are enclosed: a visitor
    could never see them."""
    keys = list(parts)
    whole = trimesh.util.concatenate([parts[k] for k in keys])
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    isect = RayMeshIntersector(whole)
    g = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    eps = 2e-4 * max(float(np.ptp(whole.vertices, 0).max()), 1e-3)
    rng = np.random.default_rng(seed)
    share = {}
    for k in keys:
        m = parts[k]
        n = min(samples, max(8, len(m.faces)))
        pts, fi = trimesh.sample.sample_surface(m, n, seed=int(rng.integers(1 << 30)))
        nor = m.face_normals[fi]
        free = np.zeros(len(pts), bool)
        for d in [None, *range(len(g))]:
            dirs = nor if d is None else np.tile(g[d], (len(pts), 1))
            ok = (nor * dirs).sum(1) > 0.05 if d is not None else np.ones(len(pts), bool)
            ok &= ~free
            if not ok.any():
                continue
            hit = isect.intersects_any(pts[ok] + nor[ok] * eps, dirs[ok])
            idx = np.flatnonzero(ok)
            free[idx[~hit]] = True
        share[k] = float(free.mean())
    return share


def drop_stray(faces: np.ndarray, verts: np.ndarray) -> tuple[np.ndarray, int]:
    """Remove a lone triangle that shoots across the model. On a closed surface the longest edge belongs to two triangles,
    so one triangle more than twice as long as every other is a tessellation fault, not something the maker drew."""
    n = 0
    while len(faces) > 50 and n < 5:
        t = verts[faces]
        longest = np.linalg.norm(t - np.roll(t, -1, axis=1), axis=2).max(1)
        i = np.argsort(-longest)[:2]
        if longest[i[0]] <= 2.0 * longest[i[1]]:
            break
        faces = np.delete(faces, i[0], axis=0)
        n += 1
    return faces, n


def _join_split_shells(parts, names, cols, rgba, notes):
    """Join complementary caps and walls that the STEP exporter split by material."""
    by_box = {}
    for k, m in parts.items():
        by_box.setdefault(tuple(m.bounds.ravel()), []).append(k)
    joined = 0
    for keys in by_box.values():
        if len(keys) != 2:
            continue
        a, b = keys
        x, y = parts[a], parts[b]
        if x.is_watertight or y.is_watertight:
            continue
        if not np.array_equal(np.unique(x.vertices, axis=0), np.unique(y.vertices, axis=0)):
            continue
        shell = trimesh.util.concatenate([x, y])
        shell.merge_vertices()
        if not (shell.is_volume and shell.body_count == 1 and shell.unique_faces().all()):
            continue
        parts[a] = shell
        del parts[b]
        cols[a] = np.asarray(rgba, float)
        notes.append(f'joined complementary surface patches {names[a]} and {names[b]} into one closed '
                     f'solid ({len(shell.faces)} faces retained); uniform display colour')
        joined += 1
    if not joined:
        raise ValueError('no complementary STEP surfaces forming one closed solid')


def _ceiling_scara(parts, names, nodes, up):
    """Dimensions from the mounting face down, not from the tips of the cables above it."""
    vertical = 'xyz'.index(up)

    def body(role):
        key, = [k for k in parts if names[k] == nodes[role]]
        return parts[key]

    def face(mesh, sign):
        # Select the largest horizontal face by its *total* area, not triangle count.
        mask = mesh.face_normals[:, vertical] * sign > .99999
        planes, indices = np.unique((mesh.triangles_center[mask, vertical] * 1000).round(3),
                                    return_inverse=True)
        if not len(planes):
            raise ValueError('no horizontal datum on the SCARA part')
        return planes[np.bincount(indices, weights=mesh.area_faces[mask]).argmax()]

    mount, forearm, spindle = body('mount'), body('forearm'), body('spindle')
    ceiling = face(mount, 1)
    underside = face(forearm, -1)
    tip = spindle.bounds[0, vertical] * 1000
    lowest = min(p.bounds[0, vertical] for p in parts.values()) * 1000
    if len({nodes['mount'], nodes['forearm'], nodes['spindle']}) != 3 or abs(lowest - tip) > .01:
        raise ValueError('expected distinct parts and the spindle at the bottom of the assembly')
    return dict(drop_mm=ceiling - tip, housing_mm=forearm.bounds[1, vertical] * 1000 - underside,
                projection_mm=underside - tip)


def load(path: str | Path, up: str = 'z', unit_scale: float = 1.0, member: str | None = None,
         drop: list[dict] | None = None, keep: str | None = None, hide_enclosed: bool = True,
         tol: tuple[float, float] = (0.2, 0.5), colours: dict | None = None, default_colour=None,
         envelope_ratio: float = 3.0, join_shell_colour: list[float] | None = None,
         rotate_x_deg: float = 0.0) -> RobotIR:
    """STEP (or a ZIP holding one) -> RobotIR with one body per named solid, outside only.

    drop     [{'match': regex, 'why': text}] removes parts by name; each rule must match something.
             Set workspace=True on one rule to measure a full swept solid before removal.
             workspace_origin_mm is the independently measured axis in the native horizontal plane.
             ceiling_scara names the mount, forearm and spindle for a vertical stroke drawing.
    keep     regex: parts that are never removed by the automatic rules (a name like 'pin' that is real hardware).
    colours  {regex: rgba} for parts the maker photos show with a clear colour; default_colour for the rest.
    join_shell_colour  opt in to joining split caps and walls with identical vertices, in this RGBA.
    rotate_x_deg  level a tilted mounting plane, about the source X axis before up-axis conversion.
    """
    if not np.isfinite(rotate_x_deg):
        raise ValueError('STEP X rotation must be finite')
    step = extract(path, member)
    glb = tessellate(step, *tol)
    sc = trimesh.load(str(glb), force='scene')
    notes: list[str] = [f'source: STEP {step.name}, tessellated with Open CASCADE (linear tolerance {tol[0]:g} mm-scale units, angular {tol[1]:g} rad)']
    if rotate_x_deg:
        rotation = trimesh.transformations.rotation_matrix(np.deg2rad(rotate_x_deg), [1, 0, 0])
        notes.append(f'levelled the assembly by rotating {rotate_x_deg} degrees about source X')
    parts: dict[str, trimesh.Trimesh] = {}
    names: dict[str, str] = {}
    cols: dict[str, np.ndarray | None] = {}
    stray = 0
    for i, node in enumerate(sc.graph.nodes_geometry):
        T, gname = sc.graph[node]
        gm = sc.geometry[gname]
        if not len(getattr(gm, 'faces', [])):
            continue
        # Apply in assembly coordinates, so off-origin parts and their placements turn together.
        if rotate_x_deg:
            T = rotation @ T
        pts = trimesh.transform_points(np.asarray(gm.vertices, float), T) * unit_scale
        faces, bad = drop_stray(np.asarray(gm.faces, np.int64), pts)
        stray += bad
        m = trimesh.Trimesh(pts, faces, process=False)
        if bad:
            m.remove_unreferenced_vertices()
        k = f'p{i}'
        parts[k] = m
        names[k] = fix_name(str(node if not str(node).startswith('=>') else gname))
        cols[k] = _colour(gm)
    if stray:
        notes.append(f'removed {stray} stray triangle(s) made by the conversion (one long triangle with no neighbour)')
    if not parts:
        raise ValueError('STEP file has no solid geometry')
    if join_shell_colour is not None:
        _join_split_shells(parts, names, cols, join_shell_colour, notes)
    total = len(parts)
    diag = float(np.linalg.norm(np.ptp(np.concatenate([m.vertices for m in parts.values()]), 0)))
    removed: dict[str, list[str]] = {}

    def remove(k, why):
        removed.setdefault(why, []).append(names[k])
        parts.pop(k)

    protect = re.compile(keep, re.I) if keep else None
    for k in list(parts):
        if protect and protect.search(names[k]):
            continue
        if ENVELOPE.search(names[k]):
            remove(k, 'working envelope / keep-out volume (by name)')
        elif FASTENER.search(names[k]):
            remove(k, 'fastener or pin (by name)')
    workspace = scara = None
    for r in drop or []:
        rx = re.compile(r['match'], re.I)
        hit = [k for k in parts if rx.search(names[k])]
        if not hit:
            raise ValueError(f"drop: nothing matches {r['match']!r}")
        if r.get('workspace'):
            if workspace is not None or len(hit) != 1 or up not in ('y', 'z') or unit_scale != 1:
                raise ValueError('expected one full STEP workspace at native scale, Y or Z up')
            # In the original assembly frame: four independently measured radii
            # and the farthest point. A bounding box alone would also fit a cube.
            plane = [0, 2] if up == 'y' else [0, 1]
            origin = np.asarray(r.get('workspace_origin_mm', (0, 0)), dtype=float)
            if origin.shape != (2,) or not np.isfinite(origin).all():
                raise ValueError('workspace_origin_mm must be two finite coordinates')
            if origin.any():
                notes.append(f'workspace measured about the base axis at {origin.tolist()} mm in the source plane')
            xy = parts[hit[0]].vertices[:, plane] * 1000 - origin
            workspace = dict(name=names[hit[0]], radii_mm=[
                *(-xy.min(axis=0)), *xy.max(axis=0), np.linalg.norm(xy, axis=1).max()])
            scara = r.get('ceiling_scara')
            if scara:
                workspace['stroke_mm'] = np.ptp(parts[hit[0]].vertices[:, 'xyz'.index(up)]) * 1000
        for k in hit:
            remove(k, r['why'])
    if len(parts) > 3:  # an oversized body (an envelope drawn as a solid) next to hardware a third its size
        ext = {k: float(np.ptp(m.vertices, 0).max()) for k, m in parts.items()}
        med = float(np.median(list(ext.values())))
        core = sorted(ext.values())[(len(ext) - 1) * 3 // 4]
        for k, e in ext.items():
            if e > envelope_ratio * max(core, 1e-6) and e > 2.0 * med and not (protect and protect.search(names[k])):
                remove(k, f'oversized body ({e:.2f} m against {core:.2f} m for the rest): working envelope')
    if hide_enclosed and len(parts) > 1:
        share = exposed({k: m for k, m in parts.items() if len(m.faces) >= 4})
        for k, s in share.items():
            if s == 0.0 and not (protect and protect.search(names[k])):
                remove(k, 'enclosed inside the housing: no line of sight to the outside')
    for why, ns in removed.items():
        notes.append(f'removed {len(ns)} part(s), {why}: ' + ', '.join(sorted(set(ns))[:8]) + (' ...' if len(set(ns)) > 8 else ''))
    if not parts:
        raise ValueError('every part was removed')
    if workspace is not None:
        extent = np.ptp(np.concatenate([m.vertices for m in parts.values()]), axis=0)
        workspace['hardware_mm'] = extent[[0, 2, 1] if up == 'y' else [0, 1, 2]] * 1000
        if scara:
            workspace.update(_ceiling_scara(parts, names, scara, up))
    notes.append(f'kept {len(parts)} of {total} parts')

    cx = [(re.compile(rx, re.I), np.asarray(c, float)) for rx, c in (colours or {}).items()]
    dflt = np.asarray(default_colour, float) if default_colour is not None else GREY
    bodies = []
    for k, m in parts.items():
        c = next((rgba for rx, rgba in cx if rx.search(names[k])), None)
        if c is None:
            c = cols[k] if cols[k] is not None else dflt
        bodies.append(Body(key=k, name=names[k], parent=None, origin=m.vertices.mean(0),
                           pieces=[Piece(np.asarray(m.vertices, float), np.asarray(m.faces, np.int64), np.asarray(c, float))]))
    if len({b.name for b in bodies}) < len(bodies):  # unique names: repeated instances get a counter
        seen: dict[str, int] = {}
        for b in bodies:
            seen[b.name] = seen.get(b.name, 0) + 1
            if seen[b.name] > 1:
                b.name = f'{b.name} #{seen[b.name]}'
    return RobotIR(bodies=bodies, joints=[], up=up, source_format='step', notes=notes, workspace=workspace)
