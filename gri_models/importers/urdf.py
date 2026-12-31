"""URDF importer (also used for Xacro once expanded): links, visuals and joints at the zero pose."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re

import numpy as np
import trimesh
import yourdfpy
from lxml import etree

from ..ir import Body, Joint, Piece, RobotIR

GREY = np.array([0.7, 0.7, 0.72, 1.0])
MAX_COLLADA_BYTES = 256 * 1024 * 1024


def parse_robot_xml(path: Path) -> tuple[etree._ElementTree, list[str]]:
    """Some makers put a URDF release number in the XML declaration itself."""
    data = Path(path).read_bytes()
    bad_version = re.match(br'^<\?xml version="(1\.0\.[12]|2\.0)"(?=\s|\?>)', data)
    notes = []
    if bad_version and Path(path).suffix.lower() == '.urdf':
        v = bad_version.group(1).decode('ascii')
        data = data[:bad_version.start(1)] + b'1.0' + data[bad_version.end(1):]
        notes.append(f'URDF: parsed XML declaration version {v} as 1.0; original file unchanged')
    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True)
    tree = etree.parse(BytesIO(data), parser)
    if tree.docinfo.doctype:
        raise ValueError('robot XML DTDs are unsupported')
    return tree, notes


def _load_collada(path: Path):
    """Load file coordinates without unit conversion; return metres per file unit.

    trimesh currently records COLLADA units but does not apply them. Neutralising
    the declaration in memory also prevents double conversion with loaders that
    do apply units. The original resolver preserves relative texture references.
    """
    with path.open('rb') as stream:
        data = stream.read(MAX_COLLADA_BYTES + 1)
    if len(data) > MAX_COLLADA_BYTES:
        raise ValueError('COLLADA file exceeds size limit')
    # Large numeric arrays are normal in DAE; bound the file, prohibit DTDs and
    # entities instead of relying on the XML parser's small text-node limit.
    parser = etree.XMLParser(resolve_entities=False, load_dtd=False, no_network=True, huge_tree=True)
    root = etree.fromstring(data.lstrip(), parser)
    if root.getroottree().docinfo.doctype:
        raise ValueError('COLLADA DTDs are unsupported')
    ns = etree.QName(root).namespace
    tag = lambda name: f'{{{ns}}}{name}' if ns else name
    if root.tag != tag('COLLADA'):
        raise ValueError('not a COLLADA document')
    assets = root.findall(tag('asset'))
    units = assets[0].findall(tag('unit')) if assets else []
    if len(assets) > 1 or len(units) > 1:
        raise ValueError('ambiguous COLLADA units')
    # COLLADA 1.4.1 asset/unit/@meter has schema default="1.0":
    # https://www.khronos.org/files/collada_schema_1_4_1.xsd
    # Only an absent attribute defaults; explicit empty/invalid values still fail.
    unit = float(units[0].get('meter', '1.0')) if units else 1.0
    if not np.isfinite(unit) or unit <= 0:
        raise ValueError('COLLADA unit must be finite and positive')
    if units:
        units[0].set('meter', '1')
        units[0].set('name', 'meter')
    def read():
        return trimesh.load(BytesIO(etree.tostring(root)), file_type='dae', force=None,
                            resolver=trimesh.resolvers.FilePathResolver(path))
    loaded = read()
    if isinstance(loaded, trimesh.Scene) and not len(loaded.geometry) and root.findall('.//' + tag('geometry')):
        # trimesh silently drops a whole geometry whose bind_material points at a material the file does not define
        # (seen in myCobot 280 Pi joint5.dae); geometry is unchanged, only that dangling colour reference is removed
        defined = {m.get('id') for m in root.iter(tag('material'))}
        dropped = 0
        for im in list(root.iter(tag('instance_material'))):
            if (im.get('target') or '').lstrip('#') not in defined:
                bm = im.getparent().getparent()
                if bm is not None and bm.tag == tag('bind_material') and bm.getparent() is not None:
                    bm.getparent().remove(bm)
                    dropped += 1
        if dropped:
            loaded = read()
        if not len(loaded.geometry):
            raise ValueError('COLLADA geometry could not be read')
    return loaded, unit


def _mesh_color(geom) -> np.ndarray | None:
    vis = getattr(geom, 'visual', None)
    try:
        if vis is not None and vis.kind == 'vertex':
            return np.asarray(vis.vertex_colors, float).mean(0) / 255
        mat = getattr(vis, 'material', None)
        if getattr(vis, 'uv', None) is not None and (getattr(mat, 'image', None) is not None
                                                      or getattr(mat, 'baseColorTexture', None) is not None):
            # textures are not shipped; keep the mean colour the texture shows on this mesh
            return np.asarray(vis.to_color().vertex_colors, float).mean(0) / 255
        if mat is not None:
            c = getattr(mat, 'main_color', None)
            if c is None and hasattr(mat, 'baseColorFactor'):
                c = mat.baseColorFactor
            if c is not None:
                c = np.asarray(c, float)
                return c / 255 if c.max() > 1 else c
    except Exception:
        pass
    return None


def _primitive(g):
    if g.box is not None:
        return trimesh.creation.box(extents=g.box.size)
    if g.cylinder is not None:
        return trimesh.creation.cylinder(radius=g.cylinder.radius, height=g.cylinder.length, sections=24)
    if g.sphere is not None:
        return trimesh.creation.icosphere(subdivisions=2, radius=g.sphere.radius)
    return None


def _resolve(fname: str, base: Path, mesh_dir: Path | None, packages: dict | None = None) -> Path | None:
    cands = []
    if fname.startswith('package://'):
        rel = fname[len('package://'):]
        pkg, _, rest = rel.partition('/')
        roots = [mesh_dir] if mesh_dir else []
        roots += list(base.parents)[:6]
        roots.append(base)  # e.g. onshape-to-robot exports: package://assets/x.stl next to the URDF
        for r in roots:
            cands += [r / rel, r / rest, r / pkg / rest]
        # last resort: the package folder named in a package.xml of the repository (e.g. grippers/robotiq_description)
        if packages and pkg in packages:
            cands.append(Path(packages[pkg]) / rest)
    elif fname.startswith('file://'):
        cands.append(Path(fname[7:]))
    else:
        # relative paths: next to the URDF, then the package root (some repos write them that way)
        cands += [base / fname, base.parent / fname, *([mesh_dir / fname] if mesh_dir else []), Path(fname)]
    return next((c for c in cands if c and c.is_file()), None)


def _flatten_mimics(tree) -> list[str]:
    """Resolve q_child = m*q_leader+b before yourdfpy computes any transforms."""
    joints = {j.get('name'): j for j in tree.getroot().findall('joint')}
    resolved, visiting, changed = {}, set(), []

    def resolve(name):
        if name not in joints:
            raise ValueError(f'mimic leader missing: {name}')
        if name in visiting:
            raise ValueError(f'cyclic mimic chain: {name}')
        if name in resolved:
            return resolved[name]
        visiting.add(name)
        mimic = joints[name].find('mimic')
        if mimic is None:
            result = (name, 1.0, 0.0)
        else:
            leader, scale, offset = resolve(mimic.get('joint'))
            m, b = float(mimic.get('multiplier', '1')), float(mimic.get('offset', '0'))
            result = (leader, m * scale, m * offset + b)
        visiting.remove(name)
        resolved[name] = result
        return result

    for name in joints:
        resolve(name)
    for name, joint in joints.items():
        mimic = joint.find('mimic')
        if mimic is not None:
            leader, scale, offset = resolved[name]
            if leader != mimic.get('joint'):
                mimic.set('joint', leader)
                mimic.set('multiplier', repr(scale))
                mimic.set('offset', repr(offset))
                changed.append(name)
    return ['mimic chains flattened to actuated leaders: ' + ', '.join(changed)] if changed else []


def _visual_markers(tree, declarations) -> tuple[set[str], list[str]]:
    """Validate explicitly reviewed nonphysical visuals against the source XML.

    Each declaration has link, why, shape ('sphere' or 'box'), count, and radius
    or size (three metres). All visuals must match; mesh geometry is never eligible.
    Names are literal, dimensions compare exactly as parsed floats, and nothing in
    the source tree (including collision/inertial data and joints) is changed.
    """
    if declarations is None:
        return set(), []
    if not isinstance(declarations, list):
        raise ValueError('omit_visual_markers must be a list of declarations')
    omitted, notes = set(), []
    for d in declarations:
        if not isinstance(d, dict):
            raise ValueError('omit_visual_markers: each declaration must be a dict')
        name, why, shape, count = (d.get(k) for k in ('link', 'why', 'shape', 'count'))
        if not isinstance(name, str) or not name.strip() or any(c in name for c in '*?[](){}|^$\\+'):
            raise ValueError('omit_visual_markers: link must be an exact name, without patterns')
        if name in omitted:
            raise ValueError(f'omit_visual_markers: duplicate link {name}')
        if not isinstance(why, str) or not why.strip():
            raise ValueError(f'omit_visual_markers: {name} requires a nonempty why')
        if shape not in ('sphere', 'box'):
            raise ValueError(f'omit_visual_markers: {name} shape must be sphere or box')
        dimension = 'radius' if shape == 'sphere' else 'size'
        if set(d) != {'link', 'why', 'shape', 'count', dimension}:
            raise ValueError(f'omit_visual_markers: {name} requires only link, why, shape, count, {dimension}')
        if type(count) is not int or count <= 0:
            raise ValueError(f'omit_visual_markers: {name} count must be a positive integer')
        value = d[dimension]
        values = [value] if shape == 'sphere' else value
        if (not isinstance(values, (list, tuple)) or len(values) != (1 if shape == 'sphere' else 3)
                or any(type(x) not in (int, float) or not np.isfinite(x) or x <= 0 for x in values)):
            raise ValueError(f'omit_visual_markers: {name} {dimension} must contain positive finite dimensions')
        links = [link for link in tree.getroot().findall('link') if link.get('name') == name]
        if len(links) != 1:
            raise ValueError(f'omit_visual_markers: unknown or ambiguous link {name}')
        visuals = links[0].findall('visual')
        if len(visuals) != count:
            raise ValueError(f'omit_visual_markers: {name} expected {count} visuals, found {len(visuals)}')
        for visual in visuals:
            geometries = visual.findall('geometry')
            shapes = [child for g in geometries for child in g if isinstance(child.tag, str)]
            if len(geometries) != 1 or len(shapes) != 1 or shapes[0].tag != shape:
                raise ValueError(f'omit_visual_markers: {name} requires exclusively {shape} visuals; meshes forbidden')
            actual = [float(x) for x in shapes[0].get(dimension, '').split()]
            if actual != list(values):
                raise ValueError(f'omit_visual_markers: {name} {shape} {dimension} mismatch')
        omitted.add(name)
        dims = ' '.join(f'{x:g}' for x in values)
        notes.append(f'nonphysical visual marker omitted: {name}, {count} {shape} visual(s), '
                     f'{dimension}={dims} m; {why.strip()} (link and joints retained)')
    return omitted, notes


def _detach_tool(tree, root):
    """Keep a complete fixed-mounted tool in its own frame before FK."""
    robot = tree.getroot()
    links = robot.findall('link')
    joints = robot.findall('joint')
    if not root or sum(l.get('name') == root for l in links) != 1:
        raise ValueError(f'unknown or ambiguous tool root: {root}')
    mounts = [j for j in joints if j.find('child').get('link') == root]
    if len(mounts) != 1 or mounts[0].get('type') != 'fixed':
        raise ValueError('tool must have one fixed mount')
    keep = {root}
    while True:
        children = {j.find('child').get('link') for j in joints if j.find('parent').get('link') in keep}
        if root in children:
            raise ValueError('cycle in tool links')
        if children <= keep:
            break
        keep.update(children)
    names = {j.get('name') for j in joints if j.find('parent').get('link') in keep}
    for j in joints:
        if j.get('name') not in names:
            robot.remove(j)
        elif j.find('mimic') is not None and j.find('mimic').get('joint') not in names:
            raise ValueError('tool mimics a joint outside its assembly')
    for link in links:
        if link.get('name') not in keep:
            robot.remove(link)
    for tr in robot.findall('transmission'):
        if any(j.get('name') not in names for j in tr.findall('joint')):
            robot.remove(tr)
    return f'Standalone tool: {root} and all descendants; removed fixed mount {mounts[0].get("name")} and host robot.'


def load(path: str | Path, mesh_dir: str | Path | None = None, cfg: dict | None = None,
         mesh_colours: bool = False, packages: dict | None = None, renames: dict | None = None,
         omit_visual_markers: list[dict] | None = None, tool_root: str | None = None) -> RobotIR:
    """renames: mesh file name exactly as written in the file -> path to use instead (corrects a wrong path
    in the source, recorded as an import note)."""
    path = Path(path)
    renames = renames or {}
    mesh_dir = Path(mesh_dir) if mesh_dir else None
    kw = dict(build_scene_graph=True, load_meshes=False, build_collision_scene_graph=False, load_collision_meshes=False)
    tree, xml_notes = parse_robot_xml(path)
    if tool_root is not None:
        xml_notes.append(_detach_tool(tree, tool_root))
    for c in tree.getroot().iter('color'):   # "0.753, 0.753, 0.753, 1": commas instead of spaces
        if ',' in (c.get('rgba') or ''):
            c.set('rgba', ' '.join(c.get('rgba').replace(',', ' ').split()))
    omitted, notes = _visual_markers(tree, omit_visual_markers)
    notes += xml_notes
    notes += _flatten_mimics(tree)
    try:
        u = yourdfpy.URDF.load(BytesIO(etree.tostring(tree)), **kw)
    except ValueError as e:
        # collision shapes yourdfpy cannot parse (e.g. <capsule>) are not needed for the visual model
        if 'Unknown tag' not in str(e):
            raise
        for c in tree.getroot().iter('collision'):
            c.getparent().remove(c)
        u = yourdfpy.URDF.load(BytesIO(etree.tostring(tree)), **kw)
    if cfg:
        u.update_cfg([cfg.get(n, 0.0) for n in u.actuated_joint_names])
    mats = {m.name: m for m in (u.robot.materials or [])}
    parent_of = {j.child: j.parent for j in u.robot.joints}
    T = {l.name: u.get_transform(l.name) for l in u.robot.links}
    cache = {}

    bodies = []
    for link in u.robot.links:
        pieces = []
        for vis in ([] if link.name in omitted else link.visuals):
            Tv = T[link.name] @ (vis.origin if vis.origin is not None else np.eye(4))
            col = None
            if vis.material is not None:
                m = vis.material if vis.material.color is not None else mats.get(vis.material.name, vis.material)
                if m.color is not None:
                    col = np.asarray(m.color.rgba, float)
            g = vis.geometry
            parts = []
            if g.mesh is not None:
                if g.mesh.filename in renames:
                    p = Path(renames[g.mesh.filename])
                    note = f'mesh path corrected: {g.mesh.filename} -> {p.name}'
                    if note not in notes:
                        notes.append(note)
                else:
                    p = _resolve(g.mesh.filename, path.parent, mesh_dir, packages)
                if p is None or not p.exists():
                    notes.append(f'missing mesh {g.mesh.filename}')
                    continue
                if p not in cache:
                    try:
                        unit = 1.0
                        if p.suffix.lower() == '.dae':
                            loaded, unit = _load_collada(p)
                        else:
                            loaded = trimesh.load(str(p), force=None)
                    except Exception as e:  # unreadable mesh: skip, but record
                        notes.append(f'unreadable mesh {p.name}: {type(e).__name__}')
                        cache[p] = []
                        continue
                    # U precedes Tm so scene translations, as well as vertices,
                    # become metres. URDF joint/visual translations remain outside.
                    U = np.diag([unit, unit, unit, 1.0])
                    items = _scene_items(loaded) if isinstance(loaded, trimesh.Scene) else [(loaded, np.eye(4))]
                    cache[p] = [(gm, U @ Tm) for gm, Tm in items]
                    if unit != 1.0:
                        notes.append(f'COLLADA units: {p.name}, {unit:g} metres per file unit')
                scale = np.asarray(g.mesh.scale if g.mesh.scale is not None else [1, 1, 1], float) * np.ones(3)
                S = np.diag([*scale, 1.0])
                parts = [(gm, Tv @ S @ Tm) for gm, Tm in cache[p]]
            else:
                tm = _primitive(g)
                if tm is not None:
                    parts = [(tm, Tv)]
            for gm, Tw in parts:
                if not len(getattr(gm, 'faces', [])):
                    continue
                v = trimesh.transform_points(np.asarray(gm.vertices, float), Tw)
                # mesh_colours: COLLADA files keep their own colours, as RViz shows them (it applies the
                # URDF material only to meshes without one)
                mc = _mesh_color(gm) if (mesh_colours or col is None) else None
                c = mc if mc is not None else col
                pieces.append(Piece(v, np.asarray(gm.faces, np.int64), np.clip(c if c is not None else GREY, 0, 1)))
        bodies.append(Body(key=link.name, name=link.name, parent=parent_of.get(link.name),
                           origin=T[link.name][:3, 3].copy(), pieces=pieces))

    joints = []
    for j in u.robot.joints:
        if j.type == 'floating':  # places the base in the world (simulation convention); it is not a joint of the robot
            notes.append(f'floating joint {j.name} ({j.parent} -> {j.child}) is the base pose in the world, not a robot joint: not counted')
            continue
        Tc = T[j.child]
        ax = np.asarray(j.axis if j.axis is not None else [1, 0, 0], float)
        ax = Tc[:3, :3] @ ax
        lim = None
        if j.limit is not None and j.type in ('revolute', 'prismatic') and j.limit.lower is not None:
            lim = (float(j.limit.lower), float(j.limit.upper))
        joints.append(Joint(name=j.name, type=j.type, parent=j.parent, child=j.child,
                            origin=Tc[:3, 3].copy(), axis=ax / (np.linalg.norm(ax) or 1), limit=lim,
                            mimic=(j.mimic.joint, float(1.0 if j.mimic.multiplier is None else j.mimic.multiplier),
                                   float(j.mimic.offset or 0.0)) if j.mimic is not None else None))
    return RobotIR(bodies=bodies, joints=joints, up='z', source_format='urdf', notes=notes)


def _scene_items(scene: trimesh.Scene):
    for node in scene.graph.nodes_geometry:
        Tm, gname = scene.graph[node]
        yield scene.geometry[gname], np.asarray(Tm, float)
