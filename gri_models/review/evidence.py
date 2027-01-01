"""Review packet for one built package: the evidence an independent reviewer receives.

review/<key>/
  view.json            what the website viewer reads (same fields as the DB meta)
  viewer-check.json    headless viewer test (website loader + explode/joint maths, scripts/model-check.ts)
  renders/*.png        800 px views drawn from the delivered GLB (front, rear, left, right, two
                       perspectives, underside, exploded, part map, close-ups)
  sheet.png            1600 x 1200 contact sheet of the renders + up to two reference images
  refs/, refs.json     reference images with their origin (see references.py)
  facts.json           identity, source, licence, specs and measurements; no production verdicts

CPU only (matplotlib + Pillow); never calls sips or other macOS image services.
"""
from __future__ import annotations

import hashlib
import gzip
from contextlib import contextmanager
import json
import re
import subprocess
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path, PurePosixPath

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from ..sources.gri_db import rest  # noqa: E402
from . import raster, references, state  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
from .. import WEBSITE as SITE
BG = '#d3d7dd'
LIGHT = np.array([0.35, 0.6, 0.72]) / np.linalg.norm([0.35, 0.6, 0.72])
VIEWS = [('front', -90, 0), ('rear', 90, 0), ('left', 180, 0), ('right', 0, 0),
         ('perspective', -50, 18), ('perspective-rear', 130, 18), ('underside', -50, -35)]
CLOSE = ['hand', 'gripper', 'fingers', 'flange', 'wrist', 'head', 'foot', 'sensor']
PALETTE = (np.array(plt.get_cmap('tab10').colors) * 255).astype(np.uint8)


def view_of(m: dict) -> dict:
    return {'cat': m['category'], 'height': m['height_m'], 'width': m['size_m'][0], 'depth': m['size_m'][1],
            'modes': m['modes'], 'bodies': [{k: b[k] for k in ('node', 'ex', 'c')} for b in m['bodies']],
            'parts': m['parts'], 'joints': m['joints']}


def viewer_check(glb: Path, m: dict, out: Path) -> dict:
    (out / 'view.json').write_text(json.dumps(view_of(m)))
    p = subprocess.run(['node', '--no-warnings', '--experimental-strip-types', 'scripts/model-check.ts', str(glb),
                        str(out / 'view.json'), '--dump', str(out / 'dump')],
                       cwd=SITE, capture_output=True, text=True, timeout=600)
    line = (p.stdout.strip().splitlines() or ['{}'])[-1]
    try:
        r = json.loads(line)
    except json.JSONDecodeError:
        r = {'checks': [{'id': 'loads', 'ok': False, 'level': 'block', 'detail': (p.stderr or line)[-300:]}], 'stats': {}}
    (out / 'viewer-check.json').write_text(json.dumps(r, indent=1))
    return r


def load_dump(out: Path):
    meta = json.loads((out / 'dump.json').read_text())
    raw = (out / 'dump.bin').read_bytes()
    n = meta['verts']
    V = np.frombuffer(raw[:n * 12], dtype=np.float32).reshape(n, 3).astype(np.float64)
    C = np.frombuffer(raw[n * 12:n * 15], dtype=np.uint8).reshape(n, 3)
    return V, C, meta['pieces']


def _project(V, yaw, pitch):
    y, p = np.radians(yaw), np.radians(pitch)
    c, s = np.cos(y), np.sin(y)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    cp, sp = np.cos(p), np.sin(p)
    P = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return V @ (P @ R).T


AX_W, AX_H, SS = 800, 760, 2   # axes size in the 800 x 800 figure, supersampling


def draw(ax, V, C, yaw, pitch, frame=None):
    W = _project(V, yaw, pitch)
    tri = W.reshape(-1, 3, 3)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nl = np.linalg.norm(nrm, axis=1, keepdims=True)
    keep = nl[:, 0] > 0
    shade = 0.32 + 0.68 * np.abs((nrm[keep] / nl[keep]) @ LIGHT)
    col = np.clip(C.reshape(-1, 3, 3)[keep, 0, :] / 255.0 * shade[:, None], 0, 1)
    tri = tri[keep]
    pts = (frame if frame is not None else tri[:, :, :2].reshape(-1, 2))
    lo, hi = pts.min(0), pts.max(0)
    pad = 0.06 * max(hi - lo)
    lo, hi = lo - pad, hi + pad
    # equal aspect filling the axes exactly, so raster pixels map 1:1 to the limits
    w, h = hi - lo
    if w / h < AX_W / AX_H:
        w = h * AX_W / AX_H
    else:
        h = w * AX_H / AX_W
    mid = (lo + hi) / 2
    x0, x1, y0, y1 = mid[0] - w / 2, mid[0] + w / 2, mid[1] - h / 2, mid[1] + h / 2
    Wp, Hp = AX_W * SS, AX_H * SS
    s = Wp / (x1 - x0)
    img = raster.zbuffer((tri[:, :, 0] - x0) * s, (y1 - tri[:, :, 1]) * s, tri[:, :, 2], col, Wp, Hp,
                         np.array(matplotlib.colors.to_rgb(BG)))
    ax.imshow(img, extent=(x0, x1, y0, y1), interpolation='antialiased')
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.axis('off')


def _save(path: Path, V, C, yaw, pitch, title, frame=None, legend=None):
    fig = plt.figure(figsize=(8, 8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 0.95 if title else 1])
    ax.set_facecolor(BG)
    draw(ax, V, C, yaw, pitch, frame)
    if title:
        fig.text(0.02, 0.965, title, fontsize=13, color='#222')
    if legend:
        for i, (name, rgb) in enumerate(legend):
            fig.text(0.02, 0.92 - i * 0.032, '\u25A0 ' + name, fontsize=12, color=np.array(rgb) / 255)
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def renders(out: Path, m: dict) -> list[tuple[str, Path]]:
    V, C, pieces = load_dump(out)
    rd = out / 'renders'
    rd.mkdir(exist_ok=True)
    files = []
    name = m.get('variant') or m['slug']
    for v, yaw, pitch in VIEWS:
        f = rd / f'{v}.png'
        _save(f, V, C, yaw, pitch, f'{name} - {v} (assembled)')
        files.append((v, f))
    # same perspective without the review caption: the still image visitors see before the 3D view loads
    _save(out / 'preview-still.png', V, C, *next((y, p) for v, y, p in VIEWS if v == 'perspective'), '')
    # exploded exactly as the viewer opens it at full slider (k = 1)
    off = np.zeros_like(V)
    for p in pieces:
        off[p['start']:p['start'] + p['count']] = p['ex']
    if 'explode' in m['modes']:
        for v, yaw, pitch in [('exploded-front', -90, 0), ('exploded-perspective', -50, 18)]:
            f = rd / f'{v}.png'
            _save(f, V + off, C, yaw, pitch, f'{name} - {v} (viewer explode slider at 100%)')
            files.append((v, f))
    else:
        # drop exploded renders left by an older build before the mode was disabled
        for v in ('exploded-front', 'exploded-perspective'):
            (rd / f'{v}.png').unlink(missing_ok=True)
    # part map: every component group in its own colour, as labelled in the viewer
    parts = sorted({p['part'] for p in pieces})
    PC = np.zeros_like(C)
    for p in pieces:
        PC[p['start']:p['start'] + p['count']] = PALETTE[parts.index(p['part']) % len(PALETTE)]
    f = rd / 'parts.png'
    _save(f, V, PC, -50, 18, f'{name} - component groups as labelled', legend=[(q or '(none)', PALETTE[i % 10]) for i, q in enumerate(parts)])
    files.append(('parts', f))
    # close-ups of the smallest meaningful groups (hands, grippers, flange, head)
    shown = 0
    for part in CLOSE:
        sel = [p for p in pieces if p['part'] == part]
        if not sel or shown == 2:
            continue
        idx = np.concatenate([np.arange(p['start'], p['start'] + p['count']) for p in sel])
        fr = _project(V[idx], -50, 18)[:, :2]
        f = rd / f'closeup-{part}.png'
        _save(f, V, C, -50, 18, f'{name} - close-up: {part}', frame=fr)
        files.append((f'closeup-{part}', f))
        shown += 1
    return files


def sheet(out: Path, files: list[tuple[str, Path]], refs: list[dict], title: str) -> Path:
    tiles = [(n, p) for n, p in files][:12 - min(len(refs), 2)] + \
        [(f"reference: {r['kind']}", out / r['file']) for r in refs[:2]]
    cols, tw = 4, 400
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (cols * tw, rows * tw + 36), (211, 215, 221))
    d = ImageDraw.Draw(S)
    d.text((10, 10), title, fill=(20, 20, 20))
    for i, (n, p) in enumerate(tiles):
        im = Image.open(p).convert('RGB')
        im.thumbnail((tw - 8, tw - 28))
        x, y = (i % cols) * tw, (i // cols) * tw + 36
        S.paste(im, (x + (tw - im.width) // 2, y + 22))
        d.text((x + 6, y + 4), n, fill=(20, 20, 20))
    f = out / 'sheet.png'
    S.save(f)
    return f


MANDATORY_RENDER_VIEWS = ('front', 'perspective', 'parts')


def _valid_image(path: Path) -> bool:
    """True when path is a nonempty file that Pillow can open and decode as an image."""
    try:
        if not path.is_file() or path.stat().st_size == 0:
            return False
        with Image.open(path) as im:
            im.load()
        return True
    except Exception:
        return False


def packet_renders_valid(out: Path) -> bool:
    """Fail-closed packet completeness: the mandatory renders (front, perspective,
    parts) must exist and be valid nonempty image files before a packet is ready
    to be declared ok or sent to visual review."""
    rd = out / 'renders'
    return all(_valid_image(rd / f'{view}.png') for view in MANDATORY_RENDER_VIEWS)


def robot_row(slug: str) -> dict:
    rows = rest('GET', f'robots?select=id,slug,name_en,model_family,category_slug,image_url,image_source_url,'
                        f'categories(name_en,name_zh),companies(name_en,website)&slug=eq.{slug}')
    return rows[0] if rows else {}


def specs(robot_id: str) -> list[dict]:
    from ..sources.figures import as_specs
    return as_specs(robot_id)


RESTRICTED = re.compile(r'confidential|proprietary|non-?commercial|not for (?:public|distribution|resale)|do not (?:copy|distribute)|'
                        r'internal use|all rights reserved|\u4fdd\u5bc6|\u673a\u5bc6|\u5185\u90e8\u8d44\u6599|\u7981\u6b62', re.I)


def _not_utf8(raw: bytes) -> bool:
    try:
        raw.decode('utf-8')
        return False
    except UnicodeDecodeError:
        return True


def step_names(path, member=None) -> dict:
    """Header, product names and any restriction wording written inside a STEP file (from a ZIP: the member that was converted)."""
    from ..importers.step import extract, fix_name
    f = extract(path, member)
    raw = f.read_bytes()
    text = raw.decode('utf-8', 'ignore') if raw.isascii() or not _not_utf8(raw) else raw.decode('gb18030', 'ignore')
    text = re.sub(r'\\X2\\((?:[0-9A-Fa-f]{4})+)\\X0\\', lambda m: bytes.fromhex(m[1]).decode('utf-16-be', 'ignore'), text)
    head = text[:text.find('ENDSEC;')]
    strings = r"'((?:[^']|'')*)'"
    products = list(dict.fromkeys(fix_name(x) for x in re.findall(r'\bPRODUCT\s*\(\s*' + strings, text)))
    hits = sorted({fix_name(x)[:200] for x in re.findall(strings, text) if RESTRICTED.search(fix_name(x))})
    return {'file': member or f.name, 'format': 'STEP', 'archive': Path(path).name if f.name != Path(path).name else None,
            'header': re.sub(r'\s+', ' ', fix_name(head))[:900], 'product_names': products[:60], 'product_count': len(products),
            'restriction_wording_in_file': hits[:20] or 'none found (every text string in the file was searched for confidential, proprietary, '
                                                        'non-commercial, internal-use and all-rights-reserved wording, English and Chinese)'}


def pinned_tree(repo: Path, commit: str) -> dict:
    """All upstream files for a small open package, including paths outside a sparse checkout."""
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('source tree requires a pinned Git commit')
    git = ['git', '--no-replace-objects', '-C', str(repo)]
    tree = subprocess.check_output([*git, 'rev-parse', commit + '^{tree}'], text=True).strip()
    raw = subprocess.check_output([*git, 'ls-tree', '-rz', tree])
    if not raw or len(raw) > 64_000:
        raise ValueError('expected a small, nonempty source tree; never truncate a notice search')
    paths = {}
    for item in raw.rstrip(b'\0').split(b'\0'):
        meta, name = item.decode('utf-8').split('\t', 1)
        paths[name] = meta
    return {'git_tree': tree, 'recursive_tree_entries': paths}


def model_names(entry: dict) -> dict:
    """Names written inside the source file (robot / model name, link and joint names)."""
    from ..sources.resolve import input_format, resolve
    try:
        res = resolve(entry['src'])
        fmt = input_format(res, entry.get('opts') or {})
        p = res.path
        if fmt == 'usd':
            from ..importers import simready
            ir = simready.load(p)
            base, = [b for b in ir.bodies if not b.parent]
            points = 1000 * np.vstack([piece.v for piece in base.pieces])
            contact = points[points[:, 2] <= points[:, 2].min() + 0.3]
            return {'file': p.name, 'name_attr': p.stem, 'links': [b.name for b in ir.bodies],
                    'joints': [f'{j.name} ({j.type}): {j.parent} to {j.child}' for j in ir.joints],
                    'axes_mm': {j.name: (1000 * j.origin).round(3).tolist() for j in ir.joints},
                    'base_contact_xy_mm': np.ptp(contact[:, :2], axis=0).round(3).tolist(),
                    'base_measurement': f'{base.name}: XY span of vertices within 0.3 mm of lowest Z, native USD pose',
                    'package_manifest_sha256': entry['src'].rsplit('!', 1)[1]}
        if fmt == 'step' or p.suffix.lower() in ('.step', '.stp', '.zip'):
            return step_names(p, ((entry.get('opts') or {}).get('step') or {}).get('member'))
        if fmt == 'xacro':
            c = ROOT / 'cache' / 'xacro' / f"{entry.get('asset') or entry['gri']}.urdf"
            p = c if c.exists() else p
        from ..importers.urdf import parse_robot_xml
        tree, _ = parse_robot_xml(p)
        root = tree.getroot()
        if root.tag == 'robot':  # URDF: only top-level joints (transmission / ros2_control blocks repeat names)
            links = [e.get('name') for e in root.findall('link')]
            joints = [f"{e.get('name')} ({e.get('type')})" for e in root.findall('joint')]
        elif root.findall('.//include'):  # MJCF split over several files: read the compiled model
            import mujoco
            mm = mujoco.MjModel.from_xml_path(str(p))
            kinds = {0: 'free', 1: 'ball', 2: 'slide', 3: 'hinge'}
            def grouped(names):  # 'arm_left_joint_1..7' -> 'arm_left_joint_<n> (hinge) x7', keeps the list readable
                count = {}
                for x in names:
                    k = re.sub(r'\d+', '<n>', x)
                    count[k] = count.get(k, 0) + 1
                return [k if c == 1 else f'{k} x{c}' for k, c in count.items()]
            links = grouped([mm.body(i).name for i in range(1, mm.nbody)])
            joints = grouped([f"{mm.joint(i).name} ({kinds[int(mm.jnt_type[i])]})" for i in range(mm.njnt)])
            joints.insert(0, f'{mm.njnt} joints in total, listed with repeated names grouped')
        else:
            links = [e.get('name') for e in root.iter('body')]
            joints = [e.get('name') for e in root.iter('joint')]
        out = {'file': res.path.name, 'name_attr': root.get('name') or root.get('model'),
               'links': links[:60], 'joints': joints[:60]}
        if root.tag == 'mujoco' and root.findall('.//include'):
            out['expanded_from'] = ('names read from the compiled MuJoCo model, which merges the included files: '
                                    + ', '.join(e.get('file') for e in root.findall('.//include')))
        args = {**(res.xacro_args or {}), **((entry.get('opts') or {}).get('xacro_args') or {})}
        if fmt == 'xacro':
            out['xacro_arguments_used'] = args
            out['expanded_from'] = 'names read from the URDF produced by expanding the xacro with these arguments'
        return out
    except Exception as e:  # source not cached: reviewer still has the repository link
        return {'error': str(e)[:200]}


def joint_axes(entry: dict) -> dict:
    """Arms built from a STEP file: the reach read from the joint axes, so nobody compares a posed outline with the reach."""
    spec = (entry.get('opts') or {}).get('size_check') or {}
    if spec.get('measure') != 'cad_axes':
        return {}
    if spec.get('projected'):
        return {'reach_from_joint_axes': {
            'radial_projections_mm': spec['dims_mm'], 'sum_mm': round(sum(spec['dims_mm']), 1),
            'published_reach_mm': spec['figure_mm'], 'file_sha256': spec['sha256'], 'how': spec['how']}}
    return {'reach_from_joint_axes': {
        'distances_mm': spec['dims_mm'], 'sum_mm': round(sum(spec['dims_mm']), 1), 'published_reach_mm': spec['figure_mm'],
        'file_sha256': spec['sha256'],
        'how': 'GRI read the joint axes (long cylinders shared by neighbouring parts) in this STEP file and measured the distances '
               'between them: shoulder offset, upper arm, forearm (or first link, second link for a SCARA). Their sum is the reach to '
               'the wrist centre, as arm makers define it. The height and outline of the posed model are not the reach.'}}


def measured(V, m: dict, pieces=None) -> dict:
    out = {'height_m': m['height_m'],
           'overall_extent_m': [m['size_m'][0], m['size_m'][1]],
           'overall_extent_note': 'width x depth of the whole model in the shipped pose, including arms or legs '
                                  'that stick out; not the base footprint',
           'moving_joints': len(m['joints']), 'components': len(m['bodies']),
           'joint_types': sorted({j['type'] for j in m['joints']})}
    roots = {b['node'] for b in m['bodies'] if not b.get('parent')}
    if len(roots) == 1 and m['joints']:
        base, label = roots, 'root link'
    else:
        # STEP solids are all roots. A default part map can also call every solid “base”.
        base = roots & {node for p in m.get('parts') or [] if p.get('part') == 'base'
                        for node in p.get('nodes') or []}
        if base == roots:
            base = set()
        label = 'labelled base component(s)'
    sel = [V[p['start']:p['start'] + p['count']] for p in pieces or [] if p['node'] in base and p['count']]
    if sel:
        ext = np.ptp(np.concatenate(sel), axis=0)
        out['base_footprint_m'] = [round(float(ext[0]), 3), round(float(ext[2]), 3)]
        out['base_footprint_note'] = f'width x depth of the {label} only (' + ', '.join(
            b['name'] for b in m['bodies'] if b['node'] in base)[:120] + ')'
    if m['category'] in ('cobot', 'industrial-arm') and len(m['joints']) > 1:
        sh = np.array(sorted(m['joints'], key=lambda j: j['depth'])[1]['origin'])
        out['reach_from_joint2_m'] = round(float(np.linalg.norm(V - sh, axis=1).max()), 3)
        out['reach_note'] = 'farthest geometry point from the 2nd joint axis in the shipped (zero) pose'
    return out


def dataset_card(res, digest: str, spdx: str, out: Path) -> tuple[str, str]:
    """A bare URDF distribution can carry its licence in the pinned dataset card."""
    match = re.fullmatch(r'(https://huggingface\.co/datasets/[\w.-]+/[\w.-]+)/resolve/([0-9a-f]{40})/.+\.zip',
                         res.repo_url)
    if not match or not re.fullmatch(r'[0-9a-f]{64}', digest):
        raise ValueError('Expected a pinned dataset and a dataset card SHA-256')
    url = f'{match[1]}/raw/{match[2]}/README.md'
    card = ROOT / 'cache' / 'downloads' / f'{digest}.txt'
    if not card.is_file() or card.is_symlink():
        raise ValueError(f'Save {url} as {card} before preparing evidence')
    data = card.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Dataset card differs from the reviewed pin')
    # Require a single, unambiguous licence and also supply the full body, which
    # can contain per-resource exceptions requiring independent review.
    header = data.decode('utf-8').splitlines()[:3]
    if not spdx or header != ['---', 'license: ' + spdx.lower(), '---']:
        raise ValueError('Dataset licence declaration does not match the package')
    target = 'original-dataset-card.txt'
    (out / target).write_bytes(data)
    return target, url


def build(entry: dict) -> Path:
    key = entry.get('asset') or entry['gri']
    d = ROOT / 'robots' / key
    m = json.loads((d / 'manifest.json').read_text())
    out = ROOT / 'review' / key
    out.mkdir(parents=True, exist_ok=True)
    chk = viewer_check(d / 'model.glb', m, out)
    robot = robot_row(m.get('robot') or key)
    (out / 'reference.jpg').unlink(missing_ok=True)
    refs = references.collect(entry, robot, out)
    files = renders(out, m) if (out / 'dump.json').exists() else []
    V, _, pieces = load_dump(out) if files else (np.zeros((1, 3)), None, None)
    company = robot.get('companies') or {}
    facts = {
        'key': key,
        'model_version': state.version(key),
        'gri_listing': {'slug': robot.get('slug'), 'name': robot.get('name_en'), 'maker': company.get('name_en'),
                        'maker_website': company.get('website'), 'family': robot.get('model_family'),
                        'category': robot.get('category_slug'),
                        'category_labels': robot.get('categories'),
                        'page': f"https://globalrobotindex.com/en/robots/{robot.get('slug')}",
                        'photo_source_page': robot.get('image_source_url')},
        'gri_specs': specs(robot['id']) if robot.get('id') else [],
        'asset': {'variant_label': m.get('variant'), 'options_shown': m.get('options', []),
                  'source_repository': m['provenance']['repository'], 'commit': m['provenance']['commit'],
                  'file_in_repository': m['provenance']['file'], 'format': m['provenance']['format'],
                  **{k: m['provenance'][k] for k in ('archive_member', 'archive_sha256') if k in m['provenance']},
                  'source_folder_url': m['source_url'], 'publisher_type': m['provenance']['origin'],
                  'names_inside_file': model_names(entry), 'import_notes': m['provenance'].get('import_notes', []),
                  **other_repositories(m), **claims(entry), **assembly_facts(entry, out)},
        'licence': licence_block(m, d / 'LICENSE', out),
        'model_on_gri': {'fidelity': m['fidelity'], 'modes_enabled': m['modes'],
                         'component_groups': [{'part': p['part'], 'components': len(p['nodes'])} for p in m['parts']],
                         'explode_note': m.get('explode_note'),
                         'limitations_shown_to_visitors': [x['en'] for x in m.get('limitations', [])],
                         **coupled_joints(m)},
        'reference_images': refs,
        'measured': {**measured(V, m, pieces), **joint_axes(entry)},
        'technical_checks': {'build': [c for c in m['verification']['checks']],
                             'viewer': chk.get('checks', []), 'stats': chk.get('stats', {})},
    }
    if entry.get('review_source_tree'):
        from ..sources.resolve import resolve
        if m.get('access') or not entry['src'].startswith('git:https://github.com/'):
            raise ValueError('only include trees of public GitHub packages')
        res = resolve(entry['src'])
        facts['licence'].update(pinned_tree(res.repo_dir, m['provenance']['commit']))
    if entry['src'].startswith('roszip:'):
        # A web reader cannot inspect a binary ZIP. Give it the publisher's actual
        # package manifest and joint description, not just our licence summary.
        from ..sources.resolve import resolve
        from zipfile import ZipFile
        res = resolve(entry['src'])
        if res.archive_sha256 != m['provenance']['archive_sha256']:
            raise ValueError('ROS archive changed since the reviewed build')
        package = res.path.parent.parent / 'package.xml'
        with ZipFile(ROOT / 'cache' / 'downloads' / f'{res.archive_sha256}.zip') as archive:
            originals = {}
            sources = [res.path]
            if entry.get('dataset_card_sha256'):
                if any(PurePosixPath(n).name.casefold() == 'package.xml' for n in archive.namelist()):
                    raise ValueError('A dataset card cannot replace a ROS package manifest')
                name, url = dataset_card(res, entry['dataset_card_sha256'], m['license_info']['spdx'], out)
                originals[name] = url
            else:
                sources.append(package)
            for path in sources:
                name = path.relative_to(res.repo_dir).as_posix()
                raw = archive.read(name)
                if path.read_bytes() != raw:
                    raise ValueError(f'Unpacked file differs from the original: {name}')
                target = 'original-' + path.name + '.txt'
                (out / target).write_bytes(raw)
                originals[target] = name
            for info in archive.infolist():
                if not info.is_dir():
                    path = res.repo_dir / info.filename
                    if (res.repo_dir.resolve() not in path.resolve().parents or path.is_symlink()
                            or path.read_bytes() != archive.read(info)):
                        raise ValueError(f'Unpacked file differs from the original: {info.filename}')
            facts['licence']['ros_package'] = {
                'original_text_files': originals,
                'archive_members': sorted(n for n in archive.namelist() if not n.endswith('/')),
            }
    if (m.get('license_info') or {}).get('spdx') == 'GPL-3.0' and m.get('corresponding_source'):
        facts['corresponding_source'] = source_packet(m, out)
    if m.get('access'):
        facts['maker_cad'] = {k: v for k, v in m['access'].items() if k != 'no_download'}
        facts['licence'] = {'note': "No licence file: the maker's own public file (class maker-cad, see facts.maker_cad)."}
    (out / 'facts.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    sheet(out, files, refs, f"{facts['gri_listing']['maker']} {facts['gri_listing']['name']} - {m.get('variant') or key}")
    for f in ('dump.bin',):
        (out / f).unlink(missing_ok=True)
    return out


def listing_sha(facts: dict) -> str:
    """Fingerprint of the GRI listing data a reviewer compared the model with."""
    blob = json.dumps([facts.get('gri_listing'), sorted(facts.get('gri_specs') or [], key=json.dumps)], sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:12]


MAX_REVIEW_TAR_BYTES = 2 * 1024 * 1024 * 1024
MAX_TAR_EXTENSION_BYTES = 1024 * 1024


@contextmanager
def bounded_review_tar(compressed):
    """Bound decompression and scan raw records BEFORE tarfile processes extensions.

    PAX size/sparse overrides are deliberately unsupported: they can change the
    parser's record boundaries relative to this scan. Bound extension chains too,
    since tarfile processes consecutive extensions recursively.
    """
    with tempfile.TemporaryFile() as raw:
        total = 0
        with gzip.GzipFile(fileobj=compressed, mode='rb') as gz:
            while chunk := gz.read(min(1024 * 1024, MAX_REVIEW_TAR_BYTES - total + 1)):
                total += len(chunk)
                if total > MAX_REVIEW_TAR_BYTES:
                    raise ValueError('decompressed tar exceeds review limit')
                raw.write(chunk)
        raw.seek(0)
        count = chain = extension_bytes = 0
        while True:
            header = raw.read(512)
            if not header or header == bytes(512):
                break
            if len(header) != 512:
                raise ValueError('truncated tar header')
            # frombuf parses only this fixed-size header, never extension payloads.
            info = tarfile.TarInfo.frombuf(header, 'utf-8', 'surrogateescape')
            count += 1
            if count > 20000 or info.size < 0:
                raise ValueError('tar record count or size invalid')
            end = raw.tell() + ((info.size + 511) // 512) * 512
            if end > total:
                raise ValueError('truncated tar payload')
            if info.type in (tarfile.XHDTYPE, tarfile.XGLTYPE, tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK):
                chain += 1
                extension_bytes += info.size
                if info.size > MAX_TAR_EXTENSION_BYTES or extension_bytes > 8 * MAX_TAR_EXTENSION_BYTES or chain > 8:
                    raise ValueError('tar extension exceeds review limit')
                payload = raw.read(info.size)
                if info.type in (tarfile.XHDTYPE, tarfile.XGLTYPE):
                    pos = 0
                    while pos < len(payload):
                        space = payload.find(b' ', pos, pos + 12)
                        if space < 0 or not payload[pos:space].isdigit():
                            raise ValueError('invalid PAX record')
                        length = int(payload[pos:space])
                        if length <= space - pos + 1 or pos + length > len(payload):
                            raise ValueError('invalid PAX record length')
                        record = payload[space + 1:pos + length]
                        key, sep, value = record.partition(b'=')
                        if not sep or not value.endswith(b'\n') or key not in {
                                b'path', b'linkpath', b'mtime', b'atime', b'ctime',
                                b'uid', b'gid', b'uname', b'gname', b'comment', b'charset', b'hdrcharset'}:
                            raise ValueError('unsupported PAX field (size/sparse overrides prohibited)')
                        pos += length
            else:
                chain = 0
                if info.type not in (tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE):
                    raise ValueError('unsupported tar record type')
                if info.size > 256 * 1024 * 1024:
                    raise ValueError('tar member exceeds review limit')
            raw.seek(end)
        raw.seek(0)
        yield raw


def source_packet(m: dict, out: Path) -> dict:
    """Download the pinned public archive; expose inert numbered files, never execute it.

    No archive paths become filesystem paths. Links, special files, traversal,
    duplicate names and oversized archives fail closed. Inventory retains original
    names and SHA256s so reviewers can follow URDF references without running code.
    """
    from ..copyleft import metadata
    result = {'metadata': m.get('corresponding_source'), 'inspection': 'unavailable'}
    stage = None
    try:
        source = metadata(m.get('corresponding_source'), m.get('provenance') or {})
        if source['bytes'] > 512 * 1024 * 1024:
            raise ValueError('archive exceeds 512 MiB review download limit')

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None

        with tempfile.TemporaryFile() as downloaded:
            digest, size = hashlib.sha256(), 0
            with urllib.request.build_opener(NoRedirect).open(source['url'], timeout=120) as response:
                while chunk := response.read(min(1024 * 1024, source['bytes'] - size + 1)):
                    size += len(chunk)
                    if size > source['bytes']:
                        raise ValueError('archive byte length mismatch')
                    digest.update(chunk)
                    downloaded.write(chunk)
            if size != source['bytes'] or digest.hexdigest() != source['sha256']:
                raise ValueError('archive SHA256 or byte length mismatch')
            downloaded.seek(0)
            stage = Path(tempfile.mkdtemp(prefix='source-packet-', dir=out))
            rows, seen, expanded = [], set(), 0
            # Numbered files cannot introduce AGENTS.md, .opencode, imports or hooks.
            with bounded_review_tar(downloaded) as raw, tarfile.open(fileobj=raw, mode='r:') as archive:
                for number, member in enumerate(archive):
                    name = PurePosixPath(member.name)
                    if (number >= 20000 or name.is_absolute() or '..' in name.parts
                            or '\\' in member.name or name.as_posix() in seen
                            or any(ord(c) < 32 for c in member.name)):
                        raise ValueError('unsafe archive path, duplicate or member limit exceeded')
                    seen.add(name.as_posix())
                    if member.isdir():
                        continue
                    if not member.isfile() or member.issparse():
                        raise ValueError('archive links, sparse and special files are not supported')
                    expanded += member.size
                    if member.size > 256 * 1024 * 1024 or expanded > 2 * 1024 * 1024 * 1024:
                        raise ValueError('archive exceeds expanded review size limit')
                    target = f'{number:05d}.txt'
                    h = hashlib.sha256()
                    with archive.extractfile(member) as src, (stage / target).open('wb') as dst:
                        while chunk := src.read(1024 * 1024):
                            h.update(chunk)
                            dst.write(chunk)
                    (stage / target).chmod(0o444)
                    rows.append({'archive_path': member.name, 'file': target,
                                 'bytes': member.size, 'sha256': h.hexdigest()})
            if not rows:
                raise ValueError('archive contains no regular files')
            relative = f'corresponding-source/{source["sha256"]}'
            final = out / relative
            final.parent.mkdir(exist_ok=True)
            # Same digest has identical contents. Never overwrite a packet being reviewed.
            if final.exists():
                if final.is_symlink():
                    raise ValueError('source packet directory is a symlink')
                for row in rows:
                    existing = final / row['file']
                    if (existing.is_symlink() or not existing.is_file()
                            or existing.stat().st_size != row['bytes']):
                        raise ValueError('existing source packet contents differ from archive')
                    with existing.open('rb') as saved:
                        if hashlib.file_digest(saved, 'sha256').hexdigest() != row['sha256']:
                            raise ValueError('existing source packet contents differ from archive')
                shutil.rmtree(stage)
            else:
                stage.rename(final)
            stage = None
            inventory = {'archive': source, 'members': [
                {**r, 'file': f'{relative}/{r["file"]}'} for r in rows]}
            inventory_path = f'{relative}/inventory.json'
            (out / inventory_path).write_text(json.dumps(inventory, indent=1))
            required = [inventory_path]
            for row in inventory['members']:
                name = PurePosixPath(row['archive_path'])
                if (row['archive_path'].endswith(source['upstream_file'])
                        or name.name in ('BUILD.md', 'catalog.py', 'requirements.txt')
                        or re.match(r'(?i)^(licen[cs]e|notice|copying)([._-]|$)', name.name)):
                    required.append(row['file'])
            converter = [r for r in inventory['members']
                         if 'gri_models' in PurePosixPath(r['archive_path']).parts
                         and r['archive_path'].endswith('.py')]
            if converter:
                entrypoint = next((r for r in converter if r['archive_path'].endswith('/build.py')), converter[0])
                required.append(entrypoint['file'])
            result.update(inspection='ready', inventory=inventory_path, required_reads=required,
                          members=inventory['members'])
            from . import source_geometry
            result['geometry'] = source_geometry.prepare(
                out, result, (m.get('provenance') or {}).get('repository', ''), ROOT / 'cache' / 'git')
            if result['geometry'].get('file'):
                required.append(result['geometry']['file'])
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'[:400]
    finally:
        if stage is not None:
            shutil.rmtree(stage, ignore_errors=True)
    return result


# Parts of facts.json that describe the rendered file rather than the evidence (identity, source,
# licence, measurements, listing). A new GLB that only changes these keeps the evidence review valid.
NOT_EVIDENCE = ('model_version', 'technical_checks', 'reference_images')


def _cm(x):
    """Measurements rounded to centimetres, so re-simplifying a mesh does not count as new evidence."""
    if isinstance(x, float):
        return round(x, 2)
    if isinstance(x, list):
        return [_cm(v) for v in x]
    if isinstance(x, dict):
        return {k: _cm(v) for k, v in x.items()}
    return x


def evidence_basis(facts: dict) -> str:
    """Fingerprint of everything the evidence reviewer judges."""
    keep = {k: v for k, v in facts.items() if k not in NOT_EVIDENCE}
    if 'measured' in keep:
        keep['measured'] = _cm(keep['measured'])
    blob = json.dumps(keep, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:12]


def licence_block(m, lic, out):
    """facts.licence. A LICENSE that combines several notices is also copied in full into the packet
    (package-LICENSE.txt): the reviewers' file reader cuts very long lines, so a JSON string can hide
    the notices after the first licence."""
    block = {'detected': m['license_info'], 'licence_file_excerpt': licence_excerpt(lic)}
    if lic.exists() and lic.read_text(errors='replace').startswith('== '):
        (out / 'package-LICENSE.txt').write_text(lic.read_text(errors='replace'))
        block['package_licence_file'] = 'package-LICENSE.txt'
    return block


def licence_excerpt(path, size=2500):
    """Start of the package LICENSE for the evidence reviewer. A file that combines several notices
    ('== <file> ==' sections) gives the start of every section, so a long first licence does not hide
    the notices after it."""
    if not path.exists():
        return None
    text = path.read_text(errors='replace')
    parts = re.split(r'(?m)^(?===[^\n]*==\s*$)', text)
    parts = [x for x in parts if x.strip()]
    if len(parts) < 2 or not text.startswith('== '):
        return text[:size]
    return '\n[...]\n'.join(x[:size] for x in parts)


def other_repositories(m: dict) -> dict:
    """Repositories besides the main source whose files the model uses (e.g. Robotiq gripper meshes on a
    Kinova arm), each with an excerpt of its notices as shipped in the package LICENSE."""
    pk = m['provenance'].get('packages')
    if not pk:
        return {}
    text = (ROOT / 'robots' / m['slug'] / 'LICENSE').read_text(errors='replace')
    out = []
    for p in pk:
        excerpts = []
        for f in p.get('notices', []):
            head = f"== {p['repository']} {f} "
            i = text.find(head)
            excerpts.append({'file': f, 'text': text[i:i + 2500] if i >= 0 else None})
        out.append({**{k: p[k] for k in ('name', 'repository', 'commit', 'path', 'license')}, 'notices': excerpts})
    return {'geometry_from_other_repositories': out}


def claims(entry: dict) -> dict:
    """Checkable pointers from the catalog (file + value, or URL + quote) on why this file is
    this product. They are claims for the reviewer to verify, never conclusions."""
    return {'claims_to_verify': list(entry['claims'])} if entry.get('claims') else {}


CONFIGS = ROOT.parent / 'pipeline' / 'configs'


def assembly_facts(entry: dict, out: Path | None = None) -> dict:
    """For a configurator assembly (catalog `asset`), or a listing's main model that stands for one
    edition (an `edition:` option): which editions and options of the listing's official configuration
    this model is shown for, with the maker's wording from the reviewed configuration file. The
    listing's specs describe its default edition (or the whole product), not necessarily these.
    When the wording comes from a maker PDF (`document: true` source), the pages are downloaded
    into the packet's sources/ folder (given `out`), because the reviewer's fetch tool cannot read PDFs."""
    main = not entry.get('asset')
    if main and not any(t.startswith('edition:') for t in entry.get('options', [])):
        return {}
    src = CONFIGS / f"{entry['gri']}.json"
    cfg = json.loads(src.read_text()) if src.exists() else {}
    sources = cfg.get('sources', {})
    editions = {e['key']: e for e in cfg.get('editions', [])}
    options = {o['key']: o for o in cfg.get('options', [])}
    shown, used = [], set()
    for tok in entry.get('options', []):
        k = tok.split(':', 1)[1] if tok.startswith('edition:') else tok
        row = editions.get(k) if tok.startswith('edition:') else options.get(k)
        item = {'token': tok, 'kind': 'edition' if tok.startswith('edition:') else 'option'}
        if row:
            item.update({'name': row.get('name_en') or row.get('label_en'),
                         'maker_description': row.get('summary_en') or row.get('detail_en'),
                         'quote': row.get('quote'), 'source': (sources.get(row.get('source')) or {}).get('url')})
            used.add(row.get('source'))
        shown.append(item)
    note = ("This model is the listing's main model. In the listing's official configurator it stands for the editions "
            'and options below; their maker wording comes from the configuration file, which is reviewed separately. '
            "The listing's specs may cover several editions." if main else
            "This model is not the listing's main model. It is shown only in the listing's official configurator, "
            'when a visitor selects the editions or options below. Their maker wording comes from the configuration '
            "file, which is reviewed separately; the listing's specs describe its default edition.")
    res = {'note': note, 'shown_for': shown}
    pdfs = {k: s for k, s in sources.items() if s.get('document') and k in used}
    if pdfs and out is not None:
        from .config import documents
        # no download time: the evidence basis must only change when the document does
        res['source_documents'] = [{k: v for k, v in d.items() if k != 'fetched_at'} for d in documents(pdfs, out)]
    return {'configurator_assembly': res}


def coupled_joints(m: dict) -> dict:
    """Joints that follow another joint (URDF mimic, MuJoCo joint equality), as the GRI viewer moves them."""
    rows = [f"{j['name']} = {j['mimic']['multiplier']:g} x {j['mimic']['joint']} + {j['mimic']['offset']:g}"
            for j in m.get('joints', []) if j.get('mimic')]
    if not rows:
        return {}
    return {'coupled_joints': {
        'note': "In joint mode the GRI viewer moves each of these joints with the joint it follows (value = multiplier "
                "x leader + offset), as the source file defines; they are not driven on their own and are not "
                "independent degrees of freedom.",
        'joints': rows}}


def refresh_specs(entry: dict) -> bool:
    """Reload the GRI listing and specs into facts.json (no re-render). True when they changed."""
    key = entry.get('asset') or entry['gri']
    out = ROOT / 'review' / key
    facts = json.loads((out / 'facts.json').read_text())
    m = json.loads((ROOT / 'robots' / key / 'manifest.json').read_text())
    robot = robot_row(m.get('robot') or key)
    before = listing_sha(facts)
    company = robot.get('companies') or {}
    facts['gri_listing'].update({'name': robot.get('name_en'), 'maker': company.get('name_en'),
                                 'maker_website': company.get('website'), 'family': robot.get('model_family'),
                                 'category': robot.get('category_slug'), 'category_labels': robot.get('categories'),
                                 'photo_source_page': robot.get('image_source_url')})
    facts['gri_specs'] = specs(robot['id']) if robot.get('id') else []
    names = model_names(entry)
    names_changed = 'error' not in names and facts['asset'].get('names_inside_file') != names
    if names_changed:
        facts['asset']['names_inside_file'] = names
    c = claims(entry).get('claims_to_verify')
    if c != facts['asset'].get('claims_to_verify'):
        facts['asset'].pop('claims_to_verify', None)
        facts['asset'].update(claims(entry))
        names_changed = True
    a = assembly_facts(entry, out).get('configurator_assembly')
    if a != facts['asset'].get('configurator_assembly'):
        facts['asset'].pop('configurator_assembly', None)
        if a:
            facts['asset']['configurator_assembly'] = a
        names_changed = True
    o = other_repositories(m).get('geometry_from_other_repositories')
    if o != facts['asset'].get('geometry_from_other_repositories'):
        facts['asset'].pop('geometry_from_other_repositories', None)
        facts['asset'].update(other_repositories(m))
        names_changed = True
    lic = (ROOT / 'robots' / key / 'LICENSE')
    licence = licence_block(m, lic, out)
    if licence != facts.get('licence'):
        facts['licence'] = licence
        names_changed = True
    if (m.get('license_info') or {}).get('spdx') == 'GPL-3.0' and m.get('corresponding_source'):
        # `review.run facts` also upgrades legacy packets without rebuilding renders.
        # source_packet revalidates the pinned archive and existing extracted bytes.
        source = source_packet(m, out)
        if source != facts.get('corresponding_source'):
            facts['corresponding_source'] = source
            names_changed = True
    changed = listing_sha(facts) != before
    if changed or names_changed:
        (out / 'facts.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    return changed or names_changed


def refresh_refs(entry: dict) -> list[dict]:
    """Collect the reference images again and rebuild the sheet, keeping the existing renders."""
    key = entry.get('asset') or entry['gri']
    out = ROOT / 'review' / key
    facts = json.loads((out / 'facts.json').read_text())
    m = json.loads((ROOT / 'robots' / key / 'manifest.json').read_text())
    refs = references.collect(entry, robot_row(m.get('robot') or key), out)
    facts['reference_images'] = refs
    (out / 'facts.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    order = [v for v, _, _ in VIEWS] + ['exploded-front', 'exploded-perspective', 'parts']
    rd = out / 'renders'
    files = [(n, rd / f'{n}.png') for n in order if (rd / f'{n}.png').exists()]
    files += [(p.stem, p) for p in sorted(rd.glob('closeup-*.png'))]
    sheet(out, files, refs, f"{facts['gri_listing']['maker']} {facts['gri_listing']['name']} - {m.get('variant') or key}")
    return refs
