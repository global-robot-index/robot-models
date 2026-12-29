"""Catalog entries for the maker-CAD class, written from the source-file inventory and the live GRI database.

  python ops/mc_catalog.py            write catalog_auto.json and the reports
  python ops/mc_catalog.py --dry      print the counts only, write nothing
  options: --tsv FILE   inventory (default ~/.local/share/gri-source-files/for-3d.tsv)
           --out DIR    output folder (default ~/.local/share/gri-models/maker-cad)
           --no-arms    do not read arm kinematics (skips the arm_sum proof: every URDF arm is reported unproven)

Reads rows with status 'ready' and has_3d_today False. An exact model only: 'family', 'hold-promise' and 'private'
rows are never read. `catalog_private.py` appends the entries to PRIVATE (hand-written entries first).

Output (all in --out):
  catalog_auto.json          list of complete catalog entries in build order (field `priority`, `group`)
  catalog_auto.counts.json   what happened to every row, auditable
  skipped.tsv                row, reason, detail  (rights, wait, shop, not maker's own, format, ambiguity ...)
  no-figure.tsv              slug, category, file, which spec the database would need
  arm-unproven.tsv           six-axis arms whose reach definition could not be shown on two models of the maker

Skip rules (reason codes in skipped.tsv):
  listing-missing / listing-not-published   the slug is not a published robot in the database
  wait                      licence column says the listing is still private or held
  rights                    licence text forbids commercial use / changes / is confidential (maker_cad.FORBIDDEN)
  artist-site               source is GrabCAD, Sketchfab, CGTrader ... (maker_cad.ARTIST_SITES)
  shop                      file from a retailer's shop: only taken when the tsv says it is the maker's own file
  not-maker                 repository of a lab or community: belongs to the open-licence catalog, not here
  format                    not readable by the importers (rar, 7z, usd, proto, dwg, folders, zip without STEP, ...)
  file-missing / no-source-url / repo-commit
  ambiguous                 several different files for one listing, or several STEP files in one zip: a person picks
  no-figure                 the database has no figure the size check can use (also written to no-figure.tsv)
  arm-unproven              see arm-unproven.tsv

Size check (maker_cad.size_check, 3 % unless noted). The measure follows the category; the figure is the live
database value (the same field maker_cad.db_figure re-reads at gate time):

  category                         spec field                     measure     remark
  humanoid, quadruped,             height_cm (else height_mm)     height      model standing at the zero pose
    mobile-manipulator
  cobot, industrial-arm,           reach_mm                       arm_sum     URDF/xacro: upper arm + forearm + joint 5 to 6
    education                                                                 within 1 %, definition shown on >= 2 models of
                                                                              the same maker (`fits`); else arm-unproven.
                                                                              STEP/zip/MJCF: max (longest side), flagged
                                                                              `tentative` (reach is measured from the shoulder
                                                                              axis, so the gate often fails these)
  actuator, reducer, other-         diameter_mm                    diameter    the middle side of the bounding box
    component, lidar, hand          wheel_diameter_mm              diameter    actuator / other-component only
  lidar, others                     height_mm                      height
  anything else                     none -> no-figure.tsv
  not used: stroke_mm (a stroke is not an extent: the extended length also needs the body length), range_m,
  fov, weights, speeds.
"""
from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
GRI = Path(os.environ.get('GRI_ROOT') or ROOT.parents[1])
SRC = Path.home() / '.local' / 'share' / 'gri-source-files'
OUT = Path.home() / '.local' / 'share' / 'gri-models' / 'maker-cad'
PRIORITY_TSV = GRI / 'data' / 'reports' / 'reader-priority-20261224.tsv'

WAIT = re.compile(r'listing still private|held listing', re.I)
MAKER_OWN = re.compile(r"the maker'?s (own|step|file|cad|urdf)|maker'?s own", re.I)

HEIGHT_CATS = {'humanoid', 'quadruped', 'mobile-manipulator'}
ARM_CATS = {'cobot', 'industrial-arm', 'education'}
PART_CATS = {'actuator', 'reducer', 'other-component', 'lidar', 'dexterous-hand'}

# (categories, database field, size-check measure, factor to mm, how)
FIGURES = [
    (HEIGHT_CATS, 'height_cm', 'height', 10.0, 'height of the whole model at the zero pose (standing)'),
    (HEIGHT_CATS, 'height_mm', 'height', 1.0, 'height of the whole model at the zero pose (standing)'),
    (ARM_CATS, 'reach_mm', 'arm_sum', 1.0, "reach as the maker's files give it: upper arm + forearm + joint 5 to joint 6"),
    (PART_CATS, 'diameter_mm', 'diameter', 1.0, 'body diameter (the two equal sides of the round body)'),
    ({'actuator', 'other-component'}, 'wheel_diameter_mm', 'diameter', 1.0, 'wheel diameter (the two equal sides of the round body)'),
    (PART_CATS, 'height_mm', 'height', 1.0, 'height of the model in the maker file orientation'),
]
BOX_FIELDS = ('dimensions_mm', 'folded_dimensions')
NEEDS = {
    'humanoid': 'height_cm', 'quadruped': 'height_cm', 'mobile-manipulator': 'height_cm',
    'cobot': 'reach_mm', 'industrial-arm': 'reach_mm', 'education': 'reach_mm',
    'actuator': 'diameter_mm (a stroke_mm alone cannot be compared with a model)', 'reducer': 'diameter_mm',
    'other-component': 'diameter_mm or height_mm', 'lidar': 'diameter_mm or height_mm',
    'dexterous-hand': 'height_mm or length (hand length)', 'amr': 'length_mm / width_mm / height_mm (no size figure in the database)',
    'drone': 'diameter_mm / wheelbase_mm',
}
# build order after the reader-priority list
GROUPS = [('humanoid', {'humanoid'}), ('legged', {'quadruped', 'biped'}), ('cobot', {'cobot', 'education'}),
          ('arm', {'industrial-arm'}), ('mobile', {'amr', 'mobile-manipulator', 'drone', 'service'}),
          ('hand', {'dexterous-hand', 'gripper'})]
STEP_EXT = ('.step', '.stp')
# The evidence review fails dof_vs_specs (gate E) for a listing with axes when the view does not say it is static
# (rokae-nb12h and robstride-06, 24 Dec 2026): every file without joints carries this notice.
STATIC = dict(en="Built from the maker's public CAD file, a static assembly: the joints are not modelled and nothing moves in the view. "
                 'Fasteners and parts hidden inside the housing are left out.',
              zh='基于厂商公开的CAD文件，为静态装配体：关节未建模，视图中各部分不会运动。紧固件及完全隐藏在外壳内部的零件已省略。')
# A STEP arm has no kinematic tree, so the part map would call every body 'base' (the visual review fails that,
# 24 Dec 2026, rokae-nb12h). Part names inside the maker's file say which body is which; what names nothing is 'arm'.
ARM_PARTS = {r'base|pedestal|基座|底座|jizuo|dizuo': 'base', r'wrist|flange|法兰|手腕|falan|shouwan': 'wrist', r'.': 'arm'}


def group_of(cat: str) -> tuple[int, str]:
    for i, (g, cats) in enumerate(GROUPS, 1):
        if cat in cats:
            return i, g
    return len(GROUPS) + 1, 'component'


# ---- database ------------------------------------------------------------------------------

class Db:
    """What the catalog needs from the GRI database. Tests give the same object filled by hand."""

    def __init__(self, robots: dict, companies: dict, specs: dict):
        self.robots, self.companies, self.specs = robots, companies, specs   # slug -> row; id -> row; (robot id, field) -> value_num

    def robot(self, slug):
        return self.robots.get(slug)

    def maker_name(self, robot) -> str:
        c = self.companies.get(robot.get('company_id')) or {}
        return c.get('short_name') or c.get('name_en') or ''

    def company_names(self, robot) -> list[str]:
        c = self.companies.get(robot.get('company_id')) or {}
        return [n for n in (c.get('short_name'), c.get('name_en')) if n]

    def figure(self, robot, field):
        v = self.specs.get((robot['id'], field))
        if isinstance(v, dict):
            v = v['num']
        return float(v) if v is not None else None

    def top(self, robot, field):
        v = self.specs.get((robot['id'], field))
        return float(v['max']) if isinstance(v, dict) and v.get('max') else None

    def text(self, robot, field):
        v = self.specs.get((robot['id'], field))
        return v.get('text') if isinstance(v, dict) else None


def load_db(slugs) -> Db:
    from gri_models.sources import gri_db
    slugs = sorted(set(slugs))
    robots = {}
    for i in range(0, len(slugs), 40):
        for r in gri_db.rest_all('robots?select=id,slug,name_en,category_slug,status,company_id&slug=in.(' + ','.join(slugs[i:i + 40]) + ')'):
            robots[r['slug']] = r
    cids = sorted({r['company_id'] for r in robots.values() if r.get('company_id')})
    companies = {}
    for i in range(0, len(cids), 40):
        for c in gri_db.rest_all('companies?select=id,name_en,short_name&id=in.(' + ','.join(cids[i:i + 40]) + ')'):
            companies[c['id']] = c
    ids = sorted(r['id'] for r in robots.values())
    from gri_models.sources.figures import figures
    specs = {(rid, k): v for rid, fs in figures(ids).items() for k, v in fs.items()}
    return Db(robots, companies, specs)


# ---- rows ----------------------------------------------------------------------------------

def read_tsv(path) -> list[dict]:
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def ready_rows(rows) -> list[dict]:
    return [r for r in rows if r['status'] == 'ready' and r['has_3d_today'] == 'False']


def origin_is_maker(origin: str, names: list[str]) -> bool:
    o = origin.strip().lower()
    if o == 'maker':
        return True
    if o.startswith('shop ') or 'copy of' in o:
        return False
    if MAKER_OWN.search(o):
        return True
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())  # noqa: E731
    return any(norm(n) and (norm(o) == norm(n) or (len(norm(o)) >= 5 and norm(n).startswith(norm(o)))
                            or (len(norm(n)) >= 5 and norm(o).startswith(norm(n)))) for n in names)


def kind_of(file: str) -> str:
    f = file.lower()
    if f.endswith('.urdf'):
        return 'urdf'
    if f.endswith('.xacro'):
        return 'xacro'
    if f.endswith('.xml'):
        return 'mjcf'
    if f.endswith(STEP_EXT):
        return 'step'
    if f.endswith('.zip'):
        return 'zip'
    if f.endswith('.glb'):
        return 'glb'
    return 'unsupported'


def zip_steps(path: Path) -> list[str] | None:
    try:
        with zipfile.ZipFile(path) as z:
            return [i.filename for i in z.infolist() if i.filename.lower().endswith(STEP_EXT) and not i.is_dir()
                    and '__macosx' not in i.filename.lower()]
    except (zipfile.BadZipFile, OSError):
        return None


_repo_cache: dict = {}


def repo_info(repo_dir: Path) -> dict | None:
    """url and full commit of the local clone."""
    if repo_dir not in _repo_cache:
        try:
            git = lambda *a: subprocess.run(['git', '-C', str(repo_dir), *a], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
            url = re.sub(r'\.git$', '', git('remote', 'get-url', 'origin'))
            _repo_cache[repo_dir] = {'url': url, 'commit': git('rev-parse', 'HEAD')}
        except (subprocess.CalledProcessError, OSError):
            _repo_cache[repo_dir] = None
    return _repo_cache[repo_dir]


def in_commit(repo_dir: Path, commit: str, rel: str) -> bool:
    return subprocess.run(['git', '-C', str(repo_dir), 'cat-file', '-e', f'{commit}:{rel}'], capture_output=True).returncode == 0


def pick_figure(cat: str, robot, db: Db):
    """(field, measure, mm, how[, extra size-check keys]) or None. A printed box says more than one height, so it comes first."""
    from gri_models.sources.figures import boxes, named
    upright = cat in HEIGHT_CATS
    if not upright and cat not in ARM_CATS - {'education'}:
        for field in BOX_FIELDS:
            text = db.text(robot, field)
            bx = boxes(text)
            if bx:
                return field, 'box', max(bx[0]['mm']), 'the printed sides', {'boxes': bx, 'text': text}
    for cats, field, measure, factor, how in FIGURES:
        if cat in cats:
            v = db.figure(robot, field)
            if v and v > 0:
                top = db.top(robot, field)
                return field, measure, v * factor, how, ({'figure_max_mm': top * factor} if top and top > v and measure == 'height' else {})
    if cat in ARM_CATS:
        return None
    for field in BOX_FIELDS:
        text = db.text(robot, field)
        n = named(text)
        for name, measure in (('height', 'height'), ('diameter', 'diameter'), ('length', 'max')):
            if n.get(name) and (measure == 'height' or not upright):
                return field, measure, n[name], f'{name} printed by the maker', {'text': text}
        if upright and boxes(text):
            bx = boxes(text)
            return field, 'box', max(bx[0]['mm']), 'the printed sides', {'boxes': bx, 'text': text}
    return None


# ---- arm kinematics --------------------------------------------------------------------------

def _rot(rpy):
    import numpy as np
    r, p, y = rpy
    cx, sx, cy, sy, cz, sz = np.cos(r), np.sin(r), np.cos(p), np.sin(p), np.cos(y), np.sin(y)
    return (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
            @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))


def urdf_joint_origins(path: Path) -> list:
    """World position (m) of every moving joint's frame at the zero pose, in file order (what the build records)."""
    import numpy as np
    from lxml import etree
    root = etree.parse(str(path), etree.XMLParser(huge_tree=True)).getroot()
    joints = []
    for j in root.findall('joint'):
        o = j.find('origin')
        xyz = [float(x) for x in (o.get('xyz', '0 0 0') if o is not None else '0 0 0').split()]
        rpy = [float(x) for x in (o.get('rpy', '0 0 0') if o is not None else '0 0 0').split()]
        T = np.eye(4)
        T[:3, :3], T[:3, 3] = _rot(rpy), xyz
        joints.append((j.get('type'), j.find('parent').get('link'), j.find('child').get('link'), T))
    by_child = {c: (p, T) for _, p, c, T in joints}
    cache: dict = {}

    def world(link, depth=0):
        if link not in by_child or depth > 200:
            return np.eye(4)
        if link not in cache:
            p, T = by_child[link]
            cache[link] = world(p, depth + 1) @ T
        return cache[link]
    return [world(c)[:3, 3] for t, p, c, T in joints if t != 'fixed']


def arm_sum_mm(path: Path, kind: str, repo_dir: Path | None = None) -> tuple[float | None, str]:
    """The maker-CAD arm_sum of a URDF or xacro (mm), or (None, why)."""
    from gri_models import maker_cad
    tmp = None
    try:
        if kind == 'xacro':
            from gri_models.importers import xacro
            tmp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR') or None)
            path = xacro.expand(path, repo_dir or path.parent, {}, Path(tmp.name) / 'arm.urdf')
        o = urdf_joint_origins(path)
        if len(o) < 6:
            return None, f'{len(o)} moving joints (a six-axis arm needs 6)'
        return maker_cad._arm_sum({'joints': [{'origin': x} for x in o]}), ''
    except Exception as x:  # noqa: BLE001 - a broken file only means "not proven"
        return None, f'{type(x).__name__}: {str(x)[:120]}'
    finally:
        if tmp:
            tmp.cleanup()


# ---- one row -> entry ----------------------------------------------------------------------------

CHOICES = Path.home() / '.local/share/gri-models/maker-cad/choices.json'   # {slug: {file, member?, use?, why}}: picked by a person


def choices() -> dict:
    return json.loads(CHOICES.read_text()) if CHOICES.exists() else {}


def build_entry(row: dict, robot: dict, db: Db, src_root: Path = SRC) -> tuple[dict | None, str, object]:
    """(entry without size check, reason, detail). reason '' means the row can become an entry and detail is a dict
    {kind, path, repo_dir}."""
    from gri_models import maker_cad
    slug, lic = row['listing'], row['licence']
    pick = choices().get(slug) or {}
    if pick and pick['file'] not in row['file']:
        return None, 'not-chosen', pick['why']
    if pick.get('use'):   # the drawing taken out of an archive the importers cannot read
        row = {**row, 'file': pick['use']}
    if WAIT.search(lic):
        return None, 'wait', lic[:120]
    if maker_cad.ARTIST_SITES.search(row['source'] + ' ' + row['page']):
        return None, 'artist-site', row['source'][:100]
    if maker_cad.FORBIDDEN.search(lic):
        return None, 'rights', lic[:120]
    if row['origin'].strip().lower().startswith('shop '):
        return None, 'shop', row['origin']
    if not origin_is_maker(row['origin'], db.company_names(robot)):
        return None, 'not-maker', row['origin']
    kind = kind_of(row['file'])
    if kind == 'unsupported':
        return None, 'format', row['file'].rsplit('.', 1)[-1] if '.' in Path(row['file']).name else 'folder'
    if not row['source'] or not row['page']:
        return None, 'no-source-url', ''
    path = src_root / row['file']
    if not path.is_file():
        return None, 'file-missing', row['file']
    opts: dict = {}
    if kind in ('step', 'zip'):
        opts['up'] = 'z'
    extra = {}
    if kind == 'zip':
        steps = zip_steps(path)
        if steps is None:
            return None, 'format', 'zip unreadable'
        if not steps:
            return None, 'format', 'zip without STEP file'
        if pick.get('member'):
            steps = [x for x in steps if pick['member'] in x]
            if len(steps) != 1:
                return None, 'ambiguous', f"choice {pick['member']} fits {len(steps)} files"
        if len(steps) > 1:
            return None, 'ambiguous', f'{len(steps)} STEP files in the zip: ' + ', '.join(sorted(steps)[:4])
        opts['step'] = {'member': steps[0]}
    if row['file'].startswith('repos/'):
        rel_all = Path(row['file']).parts
        repo_dir = src_root / 'repos' / rel_all[1]
        rel = '/'.join(rel_all[2:])
        info = repo_info(repo_dir)
        if not info:
            return None, 'repo-commit', rel_all[1]
        if not in_commit(repo_dir, info['commit'], rel):
            return None, 'repo-commit', f'{rel} is not in commit {info["commit"][:10]} of the local clone'
        src = f"git:{info['url']}@{info['commit']}:{rel}"
        source_file = row['source'] if info['commit'] in row['source'] else f"{info['url']}/blob/{info['commit']}/{rel}"
        page = row['page']
        retrieved = time.strftime('%Y-%m-%d', time.localtime((repo_dir / '.git').stat().st_mtime if (repo_dir / '.git').exists() else path.stat().st_mtime))
    else:
        src = f'file:{path}'
        source_file, page = row['source'], row['page']
        retrieved = time.strftime('%Y-%m-%d', time.localtime(path.stat().st_mtime))
        repo_dir = None
    maker = db.maker_name(robot)
    entry = dict(gri=slug, cat=robot['category_slug'], src=src, variant=robot['name_en'], access='maker-cad', maker=maker,
                 source_page=page, source_file_url=source_file, retrieved=retrieved, maker_licence=lic or 'none stated',
                 author=maker, origin='maker', opts=opts)
    if maker_cad.rights_status(entry) != 'maker-cad':
        return None, 'rights', lic[:120]
    extra['kind'] = kind
    extra['path'] = str(path)
    extra['repo_dir'] = str(repo_dir) if repo_dir else None
    return entry, '', extra


def size_check_for(entry: dict, kind: str, fig: tuple, arm_mm: float | None) -> dict:
    field, measure, mm, how, *extra = fig
    if measure == 'box':
        return {'measure': 'box', 'spec': field, 'how': how, **extra[0]}
    sc = {'figure_mm': round(mm, 3), 'spec': field, 'measure': measure, 'how': how}
    sc.update(extra[0] if extra else {})
    if measure == 'arm_sum':
        if kind in ('urdf', 'xacro'):
            sc['pivot'] = 1
        else:   # no joints in the file: the longest side, tentative
            sc.update(measure='max', how='longest side of the maker model (no joints in the file); reach is measured from the shoulder axis')
    return sc


def convert(rows: list[dict], db: Db, src_root: Path = SRC, priority: list[str] | None = None, read_arms: bool = True,
            have: set[str] | None = None) -> dict:
    """Everything the command writes: entries, skipped, no_figure, arm_unproven and counts."""
    have = have or set()
    skipped, no_fig, unproven, cand = [], [], [], {}
    per_slug: dict[str, list] = {}
    for r in rows:
        slug = r['listing']
        robot = db.robot(slug)
        if not robot:
            skipped.append((slug, r['file'], 'listing-missing', ''))
            continue
        if robot['status'] != 'published':
            skipped.append((slug, r['file'], 'listing-not-published', robot['status']))
            continue
        if slug in have:
            skipped.append((slug, r['file'], 'already-in-catalog', ''))
            continue
        entry, why, detail = build_entry(r, robot, db, src_root)
        if not entry:
            skipped.append((slug, r['file'], why, detail))
            continue
        per_slug.setdefault(slug, []).append((r, robot, entry, detail))
    # one file per listing
    viable = []
    for slug, items in per_slug.items():
        uniq = {}
        for it in items:
            uniq.setdefault(it[0]['file'], it)
        if len(uniq) > 1:
            for f in uniq:
                skipped.append((slug, f, 'ambiguous', f'{len(uniq)} different files for one listing'))
            continue
        viable.append(next(iter(uniq.values())))
    # figures and arm definitions
    figs = {}
    for r, robot, entry, extra in viable:
        slug = r['listing']
        fig = pick_figure(robot['category_slug'], robot, db)
        if not fig:
            no_fig.append((slug, robot['category_slug'], r['file'], NEEDS.get(robot['category_slug'], 'a length (height, diameter, reach) the maker publishes')))
            continue
        figs[slug] = fig
    arm_val = {}
    for r, robot, entry, extra in viable:
        slug = r['listing']
        if slug in figs and figs[slug][1] == 'arm_sum' and extra['kind'] in ('urdf', 'xacro'):
            arm_val[slug] = arm_sum_mm(Path(extra['path']), extra['kind'], Path(extra['repo_dir']) if extra['repo_dir'] else None) if read_arms else (None, 'arm kinematics not read')
    passing: dict[str, list[str]] = {}
    for slug, (mm, why) in arm_val.items():
        if mm and abs(mm - figs[slug][2]) / figs[slug][2] <= 0.01:
            passing.setdefault(db.robot(slug)['company_id'], []).append(slug)
    entries = []
    for r, robot, entry, extra in viable:
        slug, kind = r['listing'], extra['kind']
        if slug not in figs:
            continue
        fig = figs[slug]
        sc = size_check_for(entry, kind, fig, None)
        tentative = False
        if fig[1] == 'arm_sum' and kind in ('urdf', 'xacro'):
            mm, why = arm_val[slug]
            fits = sorted(passing.get(robot['company_id'], []))
            if mm is None:
                unproven.append((slug, robot['category_slug'], r['file'], '', f'{fig[2]:g}', why))
                skipped.append((slug, r['file'], 'arm-unproven', why))
                continue
            if slug not in fits or len(fits) < 2:
                detail = (f'arm sum {mm:.1f} mm against reach {fig[2]:g} mm ({abs(mm - fig[2]) / fig[2] * 100:.1f} %); '
                          + ('within 1 % but only one model of the maker shows it' if slug in fits else 'not within 1 %'))
                unproven.append((slug, robot['category_slug'], r['file'], f'{mm:.1f}', f'{fig[2]:g}', detail))
                skipped.append((slug, r['file'], 'arm-unproven', detail))
                continue
            sc['fits'] = fits
        elif fig[1] == 'arm_sum':
            tentative = True
        entry['opts']['size_check'] = sc
        if kind in ('step', 'zip') and robot['category_slug'] in ARM_CATS:
            entry['opts']['parts'] = dict(ARM_PARTS)
        if kind in ('step', 'zip', 'glb'):
            entry['limits'] = [dict(STATIC)]
        prio, grp = group_of(robot['category_slug'])
        entry['group'] = grp
        entry['auto'] = {'tsv_file': r['file'], 'kind': kind, 'tentative': tentative}
        entries.append((prio, slug, entry))
    rank = {s: i for i, s in enumerate(priority or [])}
    entries.sort(key=lambda t: (0, rank[t[1]]) if t[1] in rank else (t[0], t[1]))
    out = []
    for i, (prio, slug, e) in enumerate(entries, 1):
        e['priority'] = i
        if slug in rank:
            e['group'] = 'reader-priority'
        out.append(e)
    return {'entries': out, 'skipped': skipped, 'no_figure': no_fig, 'arm_unproven': unproven}


def counts(rows_all, rows, res) -> dict:
    from collections import Counter
    ent = res['entries']
    skip = Counter(s[2] for s in res['skipped'])
    skip_slugs = {}
    for s in res['skipped']:
        skip_slugs.setdefault(s[2], set()).add(s[0])
    return {
        'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'tsv_rows': len(rows_all), 'tsv_status': dict(Counter(f"{r['status']}/{r['has_3d_today']}" for r in rows_all)),
        'ready_rows_without_3d': len(rows), 'ready_listings_without_3d': len({r['listing'] for r in rows}),
        'entries': len(ent), 'entries_by_group': dict(Counter(e['group'] for e in ent)),
        'entries_by_category': dict(Counter(e['cat'] for e in ent)),
        'entries_by_kind': dict(Counter(e['auto']['kind'] for e in ent)),
        'entries_by_measure': dict(Counter(e['opts']['size_check']['measure'] for e in ent)),
        'entries_tentative': sum(1 for e in ent if e['auto']['tentative']),
        'entries_arm_sum_proven': sum(1 for e in ent if e['opts']['size_check']['measure'] == 'arm_sum'),
        'skipped_rows_by_reason': dict(skip), 'skipped_listings_by_reason': {k: len(v) for k, v in skip_slugs.items()},
        'no_figure_rows': len(res['no_figure']), 'no_figure_by_category': dict(Counter(n[1] for n in res['no_figure'])),
        'arm_unproven_rows': len(res['arm_unproven']),
    }


def write(out: Path, res: dict, cnt: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / 'catalog_auto.json').write_text(json.dumps(res['entries'], ensure_ascii=False, indent=1))
    (out / 'catalog_auto.counts.json').write_text(json.dumps(cnt, ensure_ascii=False, indent=1))
    for name, head, rows in (('skipped.tsv', ('slug', 'file', 'reason', 'detail'), res['skipped']),
                             ('no-figure.tsv', ('slug', 'category', 'file', 'spec needed'), res['no_figure']),
                             ('arm-unproven.tsv', ('slug', 'category', 'file', 'arm sum mm', 'reach mm', 'detail'), res['arm_unproven'])):
        with open(out / name, 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t')
            w.writerow(head)
            w.writerows(rows)


def main(argv: list[str]) -> int:
    opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d  # noqa: E731
    tsv = Path(opt('--tsv', SRC / 'for-3d.tsv'))
    out = Path(opt('--out', OUT))
    allrows = read_tsv(tsv)
    rows = ready_rows(allrows)
    db = load_db({r['listing'] for r in rows})
    priority = [r['slug'] for r in read_tsv(PRIORITY_TSV)] if PRIORITY_TSV.exists() else []
    have = set()
    os.environ['MC_NO_AUTO'] = '1'   # the hand-written entries only
    try:
        import catalog_private
        have = {e['gri'] for e in catalog_private.PRIVATE} | {e.get('asset') for e in catalog_private.PRIVATE if e.get('asset')}
    except ImportError:
        pass
    res = convert(rows, db, SRC, priority, read_arms='--no-arms' not in argv, have=have)
    cnt = counts(allrows, rows, res)
    if '--dry' not in argv:
        write(out, res, cnt)
    print(json.dumps(cnt, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
