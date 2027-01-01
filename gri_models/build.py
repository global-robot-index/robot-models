"""Build GRI robot packages: source model -> robots/<slug>/{model.glb, manifest.json, LICENSE, preview.png}.

Usage: .venv/bin/python -m gri_models.build [slug-filter] [--no-render]
(filter: comma-separated substrings of key or source; '=key' matches one key exactly)
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import __version__
from .importers import mesh as mesh_imp, mjcf, step as step_imp, urdf
from .policy import FIDELITY, MAKER_CAD, detect_spdx, license_status, modes
from .processing import explode, export, normalize, segmentation, validate
from .sources.resolve import input_format, resolve, spdx_of

ROOT = Path(__file__).resolve().parents[1]
ROBOTS = ROOT / 'robots'
FACE_BUDGET = 220_000
GENERIC_DIRS = {'urdf', 'mjcf', 'xml', 'robot', 'robots', 'model', 'models', 'description', 'right', 'left'}
r4 = lambda a: [round(float(x), 4) for x in a]


def gri_height(slug: str) -> float | None:
    try:
        from .sources import gri_db
        r = gri_db.robot_by_slug(slug)
        return gri_db.height_spec(r['id']) if r else None
    except Exception:  # offline builds still work; the check is skipped
        return None


def declared_license(d: dict, alone: bool = True) -> Path:
    """Licence file for a licence the owner declares in quoted sources (e.g. package.xml, README).

    `d` = {'spdx', 'where': [statements quoting where the owner declares it], 'holder'}. The text
    says exactly what was declared and where, then reproduces the standard licence text. With
    `alone` false the repository also has its own licence file, shipped next to this one."""
    text = (f"{d['spdx']}, as declared by the repository owner in the sources quoted below"
            + ("; the repository has no separate licence file.\n" if alone else ".\n")
            + ''.join(f'- {w}\n' for w in d['where'])
            + f"Copyright notice: {d.get('holder') or 'none is given in the repository.'}\n\n"
            + (Path(__file__).parent / 'license_texts' / f"{d['spdx']}.txt").read_text())
    out = ROOT / 'cache' / 'licenses' / f"{d['spdx'].lower()}-{hashlib.sha256(text.encode()).hexdigest()[:10]}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def combined_license(repo_dir: Path, files, declared: Path | None = None) -> Path:
    """One licence file carrying every notice that applies, e.g. the repository's licence and the
    package's own licence, each reproduced in full under the path it comes from. `declared` adds a
    licence declaration from the quoted sources."""
    parts = [f'== {f} ==\n\n' + (repo_dir / f).read_text(errors='ignore').strip() for f in files]
    if declared:
        parts.append('== additional licence declaration ==\n\n' + declared.read_text().strip())
    text = '\n\n'.join(parts) + '\n'
    out = ROOT / 'cache' / 'licenses' / f"combined-{hashlib.sha256(text.encode()).hexdigest()[:10]}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


NOTICE_FILES = re.compile(r'^(LICEN[CS]E|COPYING|NOTICE)(\.(md|txt|rst))?$', re.I)


def package_notices(r) -> list[Path]:
    """Licence and notice files that cover a package folder: the repository root first, then each
    folder down to the package (e.g. robotiq-ros LICENSE, then grippers/LICENSE)."""
    root, out = Path(r.repo_dir), []
    rel = Path(r.path).resolve().relative_to(root.resolve())
    for depth in range(len(rel.parts) + 1):
        d = root.joinpath(*rel.parts[:depth])
        out += sorted(p for p in d.iterdir() if p.is_file() and NOTICE_FILES.match(p.name)) if d.is_dir() else []
    return out


def with_package_licences(main: Path | None, main_label: str, used) -> Path:
    """The package's licence file plus the notices of every other repository whose files it uses,
    each under '== <repository> <path> =='. The main licence stays first (its first line is the attribution)."""
    blocks = []
    if main:
        body = main.read_text(errors='ignore').strip()
        blocks.append(body if body.startswith('== ') else f'== {main_label} ==\n\n{body}')
    for _, r in used:
        for f in package_notices(r):
            blocks.append(f"== {r.repo_url} {f.relative_to(r.repo_dir)} (at {r.commit[:12]}) ==\n\n"
                          + f.read_text(errors='ignore').strip())
    text = '\n\n'.join(blocks) + '\n'
    out = ROOT / 'cache' / 'licenses' / f"combined-{hashlib.sha256(text.encode()).hexdigest()[:10]}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def initial_pose(path):
    """Joint positions from the maker's ros2_control block (state_interface position initial_value)."""
    out = {}
    tree, _ = urdf.parse_robot_xml(path)
    for rc in tree.getroot().iter('ros2_control'):
        for j in rc.iter('joint'):
            for s in j.findall('state_interface'):
                p = s.find('param[@name="initial_value"]')
                if s.get('name') == 'position' and p is not None and p.text:
                    out[j.get('name')] = float(p.text)
    return out


def _renames(res, opts):
    """opts.mesh_paths: mesh name as written in the source -> repository-relative path of the real file."""
    return {k: str(res.repo_dir / v) for k, v in (opts.get('mesh_paths') or {}).items()}


def load_ir(res, opts):
    cfg = opts.get('cfg')
    fmt = input_format(res, opts)
    if fmt == 'usd':
        from .importers import simready
        return simready.load(res.path)
    if fmt == 'mjcf':
        return mjcf.load(res.path, keyframe=opts.get('keyframe', 0), cfg=cfg)
    if fmt == 'urdf':
        if cfg == 'ros2_control':
            cfg = initial_pose(res.path)
        return urdf.load(res.path, mesh_dir=res.mesh_dir, cfg=cfg, mesh_colours=bool(opts.get('mesh_colours')), renames=_renames(res, opts),
                         omit_visual_markers=opts.get('omit_visual_markers'))
    if fmt == 'xacro':
        from .importers import xacro
        if 'xacro_mount' in opts:
            # Some manufacturers distribute just the ROS package's data submodule.
            # Reproduce that layout for both nested $(find) and package:// references.
            opts = opts.copy()
            mount = opts.pop('xacro_mount')
            if not re.fullmatch(r'[a-zA-Z]\w*/[a-zA-Z][\w-]*', mount):
                raise ValueError('expected Xacro mount package/subdirectory')
            pkg, folder = mount.split('/')
            if pkg in (res.packages or {}) or pkg in (opts.get('packages') or {}) or pkg in xacro.packages(res.repo_dir):
                raise ValueError(f'duplicate Xacro package: {pkg}')
            with tempfile.TemporaryDirectory(prefix='gri-ros-') as tmp:
                (Path(tmp) / folder).symlink_to(res.repo_dir.resolve(), target_is_directory=True)
                ir = load_ir(replace(res, packages={**(res.packages or {}), pkg: tmp}), opts)
            ir.notes.append(f'ROS data repository mounted at {mount}')
            return ir
        args = {**(res.xacro_args or {}), **(opts.get('xacro_args') or {})}
        # '{repo}' in an argument stands for the local clone (some xacros want absolute package paths)
        args = {k: v.replace('{repo}', str(res.repo_dir)) if isinstance(v, str) else v for k, v in args.items()}
        out = ROOT / 'cache' / 'xacro' / f"{opts.get('_slug', res.path.stem)}.urdf"
        out.parent.mkdir(parents=True, exist_ok=True)
        # packages the xacro needs from other repositories, each pinned as a git: source of the package folder
        extra = {k: resolve(v) for k, v in (opts.get('packages') or {}).items()}
        found = {**(res.packages or {}), **{k: str(r.path) for k, r in extra.items()}}
        palette = opts.get('omit_material_include')
        kwargs = {'omit_material_include': palette} if palette else {}
        if opts.get('xacro_env_properties'):
            kwargs['env_properties'] = opts['xacro_env_properties']
        path = xacro.expand(res.path, res.repo_dir, args, out, found, **kwargs)
        pkgs = {**xacro.packages(res.repo_dir), **{k: Path(v) for k, v in found.items()}}
        if cfg != 'ros2_control':
            ir = urdf.load(path, mesh_dir=res.mesh_dir, cfg=cfg, mesh_colours=bool(opts.get('mesh_colours')), renames=_renames(res, opts), packages=pkgs,
                           omit_visual_markers=opts.get('omit_visual_markers'), tool_root=opts.get('tool_root'))
        else:
            cfg = initial_pose(path)
            ir = urdf.load(path, mesh_dir=res.mesh_dir, cfg=cfg, mesh_colours=bool(opts.get('mesh_colours')), renames=_renames(res, opts), packages=pkgs,
                           omit_visual_markers=opts.get('omit_visual_markers'), tool_root=opts.get('tool_root'))
            ir.notes.append('pose: initial joint positions from the ros2_control block of the source files ' + ', '.join(f'{k}={v:g}' for k, v in cfg.items() if v))
        text = Path(path).read_text(errors='ignore')
        if palette:
            ir.notes.append(f'colour palette omitted before Xacro expansion: {palette}; display colours supplied separately')
        if opts.get('xacro_env_properties'):
            ir.notes.append(f"Xacro environment properties fixed for this variant: {opts['xacro_env_properties']}")
        # A macro can also contribute a visual primitive with no filename left after expansion.
        macros = set(opts.get('include_macro_notices', ()))
        if not macros.issubset(extra):
            raise ValueError(f'unknown Xacro package for attribution: {sorted(macros - extra.keys())}')
        ir.packages_used = [(k, r) for k, r in extra.items()
                            if k in macros or f'package://{k}/' in text or str(r.path) in text]
        for k, r in extra.items():
            ir.notes.append(f'xacro package {k} taken from {r.repo_url} at {r.commit[:12]}')
        return ir
    if fmt == 'step':
        return step_imp.load(res.path, up=opts.get('up', 'z'), unit_scale=opts.get('unit_scale', 1.0), **(opts.get('step') or {}))
    return mesh_imp.load(res.path, up=opts.get('up', 'y'), unit_scale=opts.get('unit_scale', 1.0))


def explode_note(splits=None):
    """What the exploded view separates; names pieces GRI split out of a source link."""
    if not splits:
        return 'Visual separation of the documented links; not a disassembly procedure.'
    names = sorted({f"{r['name']} (from {r['body']})" for r in splits})
    return ('Visual separation of the documented links, plus pieces GRI split out of a link for display: '
            + ', '.join(names) + '; not a disassembly procedure.')


def linear_to_display(rgba):
    """Linear RGB(A) colour -> display (sRGB) values; alpha unchanged."""
    c = np.clip(np.asarray(rgba, dtype=float), 0, 1)
    rgb = np.where(c[:3] <= 0.0031308, c[:3] * 12.92, 1.055 * c[:3] ** (1 / 2.4) - 0.055)
    return np.concatenate([rgb, c[3:]])


def _retained_joints(joints):
    """Keep visual motion and its drivers, removing dangling dependencies transitively."""
    available = {j['name']: j for j in joints}
    while True:
        dangling = [name for name, j in available.items()
                    if j.get('mimic') and j['mimic']['joint'] not in available]
        if not dangling:
            break
        for name in dangling:
            del available[name]
    needed = {name for name, j in available.items() if j['moves']}
    pending = list(needed)
    while pending:
        j = available[pending.pop()]
        if j.get('mimic'):
            leader = j['mimic']['joint']
            if leader not in needed:
                needed.add(leader)
                pending.append(leader)
    return [j for j in joints if j['name'] in needed]


def build(entry: dict, render: bool = True) -> dict:
    # 'asset' entries are extra assemblies of one GRI robot (e.g. G1 with Dex3-1 hands), stored under their own key
    slug, cat = entry.get('asset') or entry['gri'], entry['cat']
    opts = {**entry.get('opts', {}), '_slug': slug}
    res = resolve(entry['src'])
    ir = load_ir(res, opts)
    if opts.get('export_speck'):
        from .processing import split
        split.remove_export_speck(ir, opts['export_speck'])
    if opts.get('shared_visual'):  # two successive links with identical geometry render once (see split.shared_visual)
        from .processing import split
        split.shared_visual(ir, opts['shared_visual'])
    if repeated := opts.get('repeated_components'):
        from .processing import split
        bom = res.path.with_name(repeated['csv'])
        if bom.is_symlink() or hashlib.sha256(bom.read_bytes()).hexdigest() != repeated['sha256']:
            raise ValueError('CAD component list differs from the reviewed export')
        for parent, child in repeated['pairs']:
            split.repeated_component(ir, bom, parent, child)
    if opts.get('drop'):
        from .processing import split
        split.drop(ir, opts['drop'])
    if opts.get('split'):
        from .processing import split
        opts['parts'] = {**split.split(ir, opts['split']), **(opts.get('parts') or {})}
    if opts.get('colours_linear'):
        # some exporters (Blender) write linear colours; GRI packages store display (sRGB) values.
        # A regex limits the conversion to matching links when one model mixes both (Franka arm vs hand files).
        only = opts['colours_linear'] if isinstance(opts['colours_linear'], str) else None
        done = []
        for b in ir.bodies:
            if only and not re.search(only, b.name):
                continue
            done.append(b.name)
            for p in b.pieces:
                p.rgba = linear_to_display(p.rgba)
        ir.notes.append('colours: the source files store linear colour values; converted to display (sRGB) values'
                        + (f' for {", ".join(done)}' if only else ''))
    if opts.get('neutral_floor'):
        # Keep accent colours and pale labels on very dark industrial finishes.
        floor = opts['neutral_floor']
        if not 0 < floor < 1:
            raise ValueError('Expected a display grey between 0 and 1')
        for b in ir.bodies:
            for p in b.pieces:
                if np.ptp(p.rgba[:3]) < 1e-6 and max(p.rgba[:3]) < floor:
                    p.rgba = np.array([floor, floor, floor, p.rgba[3]])
        ir.notes.append(f'colours: darkest neutral finishes lifted to display grey {floor} for contrast')
    if opts.get('colour'):
        # one neutral finish when the source colours misrepresent the product (disclosed as a limitation)
        for b in ir.bodies:
            for p in b.pieces:
                p.rgba = np.asarray(opts['colour'], dtype=float)
        ir.notes.append(f'colours: source colours replaced by one neutral finish {list(opts["colour"])}')
    if opts.get('part_colours'):
        # one main colour for a whole part where the maker's photo clearly shows one: {body-name regex: rgba}; mixed parts stay as they are
        done = []
        for b in ir.bodies:
            for pat, rgba in opts['part_colours'].items():
                if re.search(pat, b.name):
                    for p in b.pieces:
                        p.rgba = np.asarray(rgba, dtype=float)
                    done.append(b.name)
                    break
        ir.notes.append('colours: one main colour per part as shown in the maker\'s photo for ' + ', '.join(done))
    if finish := opts.get('component_colour'):
        from .processing import split
        split.colour_component(ir, finish)
    n = normalize.normalize(ir, upright=opts.get('upright', False), yaw_deg=opts.get('yaw_deg', 0.0),
                            scale=opts.get('scale', 1.0))
    meshes, xpos = n['meshes'], n['xpos']
    parent = {b.key: b.parent for b in ir.bodies}
    names = {b.key: b.name for b in ir.bodies}
    gparent = explode.geo_parent_map(parent, set(meshes))
    gdepth = explode.geo_depth(gparent)
    sizes = {k: float(np.ptp(v, 0).max()) for k, (v, _, _) in meshes.items()}
    part_of = segmentation.assign(cat, {k: names[k] for k in meshes}, gdepth, opts.get('parts'), gparent, sizes)
    cent = {k: v.mean(0) for k, (v, _, _) in meshes.items()}
    ex = explode.vectors(gparent, cent, xpos, opts.get('explode', 1.0))
    keys = list(meshes)
    node_of = {k: (k if re.fullmatch(r'b\d+', k) else f'n{i}') for i, k in enumerate(keys)}

    out_dir = ROBOTS / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    glb = out_dir / 'model.glb'
    faces = export.write_glb(meshes, node_of, ROOT / 'cache' / 'raw' / f'{slug}.glb', glb, opts.get('faces', FACE_BUDGET),
                             opts.get('max_error'))

    bodies = [{'node': node_of[k], 'name': names[k], 'part': part_of[k], 'parent': node_of.get(gparent[k]),
               'ex': r4(ex[k]), 'c': r4(cent[k]), 'faces': int(len(meshes[k][1]))} for k in keys]
    groups: dict[str, list[str]] = {}
    for k in keys:
        groups.setdefault(part_of[k], []).append(k)
    fields = segmentation.FIELDS.get(segmentation.scheme(cat), {})
    parts = []
    for p, ks in groups.items():
        pts = np.array([cent[k] for k in ks])
        anchor = pts[np.argmin(np.linalg.norm(pts - pts.mean(0), axis=1))]  # a label sits on real geometry
        parts.append({'part': p, 'nodes': [node_of[k] for k in ks], 'anchor': r4(anchor), 'fields': fields.get(p, [])})

    children: dict[str | None, list[str]] = {}
    for k, p in parent.items():
        children.setdefault(p, []).append(k)
    def subtree(k):
        out, st = [], [k]
        while st:
            c = st.pop(); out.append(c); st += children.get(c, [])
        return out
    depth = {}
    for k in parent:
        d, p = 0, parent[k]
        while p is not None:
            d += 1; p = parent[p]
        depth[k] = d
    joints = []
    motion = opts.get('motion')  # regex: only these joints are animated
    if motion:
        held = [j['name'] for j in n['joints'] if not re.fullmatch(motion, j['name'])]
        ir.notes.append(f'motion: {len(held)} joints are excluded from animation by the package motion filter, '
                        f'which animates only the joints it matches ({", ".join(held[:6])}'
                        f'{", ..." if len(held) > 6 else ""})')
    # joint ranges the maker publishes, for files that leave a joint unlimited (continuous): {name: (lo, hi)}
    lims = opts.get('joint_limits') or {}
    unknown = set(lims) - {j['name'] for j in n['joints']}
    if unknown:
        raise KeyError(f'joint_limits: no joint named {sorted(unknown)}')
    if lims:
        ir.notes.append('joint ranges from the maker\'s published specifications: '
                        + ', '.join(f'{k} {lo:g} to {hi:g}' for k, (lo, hi) in lims.items()))
    for j in n['joints']:
        if motion and not re.fullmatch(motion, j['name']):
            continue
        if j['name'] in lims:
            j = {**j, 'limit': [float(x) for x in lims[j['name']]],
                 'type': 'revolute' if j['type'] == 'continuous' else j['type']}
        moves = [node_of[k] for k in subtree(j['child']) if k in meshes]
        joints.append({'name': j['name'], 'type': j['type'], 'origin': r4(j['origin']), 'axis': r4(j['axis']),
                       'limit': [round(x, 4) for x in j['limit']] if j['limit'] else None,
                       'depth': depth[j['child']], 'child': node_of.get(j['child']), 'moves': moves})
        if j.get('mimic'):  # a coupled joint follows its leader (q = multiplier * q_leader + offset)
            joints[-1]['mimic'] = {'joint': j['mimic'][0], 'multiplier': round(j['mimic'][1], 6), 'offset': round(j['mimic'][2], 6)}
    # a coupled joint whose leader is not animated would swing on its own: keep it still as well
    joints = _retained_joints(joints)

    if entry.get('license_file') and entry.get('declared_license'):  # repository licence file + a manifest licence
        files = entry['license_file']
        res.license_file = combined_license(res.repo_dir, [files] if isinstance(files, str) else files,
                                            declared_license(entry['declared_license'], alone=False))
        res.license_text = res.license_file.read_text()
    elif isinstance(entry.get('license_file'), (list, tuple)):  # several notices apply (repository + package)
        res.license_file = combined_license(res.repo_dir, entry['license_file'])
        res.license_text = res.license_file.read_text()
    elif entry.get('license_file'):  # e.g. REUSE-style repos with a LICENSES/ folder instead of one LICENSE
        res.license_file = res.repo_dir / entry['license_file']
        res.license_text = res.license_file.read_text(errors='ignore')
    elif entry.get('declared_license'):
        res.license_file = declared_license(entry['declared_license'])
        res.license_text = res.license_file.read_text()
    mc = entry.get('access') == 'maker-cad'
    if mc:
        from . import maker_cad
        res.license_file = maker_cad.notice(entry, res)
        res.license_text = res.license_file.read_text()
        spdx = MAKER_CAD
        lic_status = maker_cad.rights_status(entry, res)
        maker_cad.exclude_from_git(slug)
    else:
        spdx = spdx_of(res, entry.get('license') or (entry.get('declared_license') or {}).get('spdx'))
        lic_status = license_status(spdx)
    corresponding_source = source_verification = None
    if spdx == 'GPL-3.0' and entry.get('corresponding_source'):
        from .copyleft import prepare
        corresponding_source, source_verification = prepare(
            entry['corresponding_source'],
            {'commit': res.commit,
             'file': str(res.path.relative_to(res.repo_dir)) if res.repo_dir in res.path.parents else res.path.name},
            ROOT / 'cache')
        if res.license_file:
            lic_status = 'share-alike'
    used = getattr(ir, 'packages_used', None) or []
    others = []
    for k, r in used:  # geometry from another repository (e.g. Robotiq grippers on a Kinova arm) keeps its notices
        notices = package_notices(r)
        o_spdx = detect_spdx(notices[0].read_text(errors='ignore')) if notices else None
        others.append({'name': k, 'repository': r.repo_url, 'commit': r.commit,
                       'path': str(Path(r.path).resolve().relative_to(Path(r.repo_dir).resolve())),
                       'license': o_spdx, 'notices': [str(f.relative_to(r.repo_dir)) for f in notices]})
        if license_status(o_spdx) not in ('allowed', 'share-alike'):
            lic_status = license_status(o_spdx)
    if used:
        main = res.license_file
        label = f"{res.repo_url} {Path(main).resolve().relative_to(Path(res.repo_dir).resolve())}" if main and Path(res.repo_dir).resolve() in Path(main).resolve().parents else res.repo_url
        res.license_file = with_package_licences(main, label, used)
        res.license_text = res.license_file.read_text()
    fid = entry.get('fidelity', 3)
    w, h, d = n['size']
    src_name = entry['source_label'] if entry.get('source_label') else f"{entry['maker']} public CAD file" if mc else 'MuJoCo Menagerie' if entry['src'].startswith('menagerie:') else res.repo_url.split('github.com/')[-1]
    folder = entry['src'].split(':', 1)[1].split('/')[0] if entry['src'].startswith('menagerie:') else res.path.parent.name
    if folder.lower() == 'xacro':  # '<pkg>/xacro/robot.xacro' -> '<pkg>'
        folder = res.path.parent.parent.name
    elif folder.lower() in GENERIC_DIRS:  # '.../urdf/m1013.urdf' -> 'm1013', not 'urdf'
        folder = res.path.name.split('.')[0]
    attribution = next((x for x in res.license_text.strip().splitlines() if x.strip() and not x.startswith('== ')), '')[:160]
    sha = hashlib.sha256(res.path.read_bytes()).hexdigest() if mc else ''
    if res.license_file:
        shutil.copy(res.license_file, out_dir / 'LICENSE')
    manifest = {
        'schema': 'gri-robot-package/1',
        'slug': slug, 'robot': entry['gri'], 'asset': bool(entry.get('asset')), 'options': sorted(entry.get('options', [])),
        # configurator options an edition ships as standard that this geometry does not show
        **({'not_shown': sorted(entry['not_shown'])} if entry.get('not_shown') else {}),
        'category': cat, 'variant': entry.get('variant', ''),
        'model': {'file': 'model.glb', 'format': 'glb', 'compression': 'EXT_meshopt_compression', 'units': 'm',
                  'up': '+y', 'ground': 'y=0', 'nodes': len(bodies), 'faces': faces, 'bytes': glb.stat().st_size},
        'height_m': round(h, 3), 'size_m': [round(w, 3), round(d, 3), round(h, 3)],
        'faces': faces, 'bytes': glb.stat().st_size,
        'fidelity': {'level': fid, 'key': FIDELITY[fid][0], 'label': FIDELITY[fid][1]},
        # explode=0: the explode vectors are all zero, so the exploded view would separate nothing
        'modes': (modes(fid, len(parts), len(joints), opts.get('internals', False)) if opts.get('explode', 1.0) != 0 else
                  [x for x in modes(fid, len(parts), len(joints), opts.get('internals', False)) if x != 'explode']),
        'bodies': bodies, 'parts': parts, 'joints': joints,
        'source': src_name if mc else f'{src_name} / {folder}', 'source_url': entry['source_page'] if mc else res.page_url,
        'license': (f"{entry['maker']}'s own public CAD file; view only; not offered as open data" if mc else f'{spdx or "unknown"}: {attribution}'),
        'provenance': {'repository': entry['source_page'] if mc else res.repo_url, 'commit': (res.commit or sha[:12]) if mc else res.commit,
                       'file': res.archive_path or (str(res.path.relative_to(res.repo_dir)) if res.repo_dir in res.path.parents else res.path.name),
                       **({'archive_member': res.archive_member, 'archive_sha256': res.archive_sha256} if res.archive_path else {}),
                        'format': input_format(res, opts), 'author': entry.get('author', ''), 'origin': 'maker-cad' if mc else entry.get('origin', 'lab'),
                       'converted': {'tool': f'gri-models {__version__}', 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())},
                       'ai': {'used': False}, 'import_notes': ir.notes[:20],
                       # other repositories whose files (meshes) this model uses, with their licences
                       **({'packages': others} if others else {})},
        'license_info': {'spdx': spdx, 'status': lic_status, 'file': 'LICENSE' if res.license_file else None,
                         'attribution': attribution},
        'explode_note': 'No exploded view: all parts are shown together as one group.' if mc and len(parts) < 2 else explode_note(opts.get('split')),
        **({'access': maker_cad.access_record(entry, res, sha)} if mc else {}),
        # known differences from the real product, shown to visitors next to the viewer
        'limitations': list(entry.get('limits', [])),
        'photo_resolution': list(entry.get('photo_resolution', [])),
    }
    vopts = {**opts, '_verts': np.concatenate([v for v, _, _ in meshes.values()]), '_workspace': ir.workspace} if mc else opts
    if mc and (opts.get('size_check') or {}).get('core'):
        import trimesh
        whole = trimesh.util.concatenate([trimesh.Trimesh(v, f, process=False) for v, f, _ in meshes.values()])
        vopts['_points'] = trimesh.sample.sample_surface(whole, 300_000, seed=7)[0] * 1000
    definition = (opts.get('size_check') or {}).get('definition')
    if mc and definition and (opts.get('cfg') or definition == 'axial_reach'):
        # Check the maker's complete kinematic chain even when the web view is static.
        nz = n
        if opts.get('cfg'):
            nz = normalize.normalize(load_ir(res, {**opts, 'cfg': None}), upright=opts.get('upright', False),
                                     yaw_deg=opts.get('yaw_deg', 0.0), scale=opts.get('scale', 1.0))
        vopts['_zero_joints'] = nz['joints']
    manifest['verification'] = validate.run(manifest, glb, vopts, gri_height(entry['gri']))
    if corresponding_source:
        manifest['corresponding_source'] = corresponding_source
        manifest['corresponding_source_verification'] = source_verification
    (out_dir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    if render:
        from .processing import render as rnd
        rnd.preview(meshes, ex, out_dir / 'preview.png', title=f"{slug} - {manifest['variant']}")
    return manifest


def main(argv):
    from catalog import CATALOG
    flt = next((a for a in argv if not a.startswith('--')), '')
    render = '--no-render' not in argv
    for e in CATALOG:
        key = e.get('asset') or e['gri']
        if flt and not any(key == f[1:] if f.startswith('=') else (f in key or f in e['src']) for f in flt.split(',')):
            continue
        t = time.time()
        try:
            m = build(e, render)
            v = m['verification']
            print(f"{key}: {m['model']['nodes']} bodies, {len(m['joints'])} joints, {m['faces']} faces, "
                  f"{m['bytes'] // 1024} KB, h={m['height_m']} m, parts={[p['part'] for p in m['parts']]}, "
                  f"licence={m['license_info']['spdx']}({m['license_info']['status']}), checks={v['status']} "
                  f"{[c['id'] for c in v['checks'] if not c['ok']]} [{time.time() - t:.0f}s]", flush=True)
        except Exception as ex:
            print(f"{key}: ERROR {type(ex).__name__}: {ex}", flush=True)


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT))
    main(sys.argv[1:])
