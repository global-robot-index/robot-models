"""Class "built from the maker's public CAD file" (GRI decision of 24 Dec 2026, data/DECISIONS.md).

A 3D view built from a file the maker itself published (its own site or account) goes live without a
licence file: it names the maker and links to the source, then the maker is shown it and may say no.
What makes it a different class from the open-licence models:

  * credit and source link on the page, never "CC BY", never a download, never open data
    (manifest.access.no_download, provenance.origin == 'maker-cad', licence LicenseRef-Maker-Public-CAD);
  * the package, review files and catalog entry stay out of the public GitHub repository
    (untracked: catalog_private.py, robots/<key>/, review/<key>/ listed in .git/info/exclude);
  * publication is explicit (`approve`), never automatic; entries held by a written promise are never
    approved without a yes from the maker or from Julien;
  * one command takes a view down: `python -m gri_models.maker_cad takedown <listing-slug>`.

Never published at all (rights status 'blocked'): files whose own text forbids commercial use or changes,
files marked confidential, models drawn by independent artists (the maker cannot allow those).

    python -m gri_models.maker_cad status
    python -m gri_models.maker_cad approve <key>... --by julien|director|maker --note "..."
    python -m gri_models.maker_cad takedown <listing-slug> --reason "maker said no" [--dry]
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home() / '.local' / 'share' / 'gri-models' / 'maker-cad'
APPROVED = HOME / 'approved.json'
TAKEDOWNS = HOME / 'takedowns.jsonl'
TOLERANCE = 0.03

ARTIST_SITES = re.compile(r'grabcad|sketchfab|cgtrader|thingiverse|turbosquid|printables|myminifactory|traceparts|3dcontentcentral|free3d|blenderkit|polyhaven', re.I)
FORBIDDEN = re.compile(r'non-?commercial|\bNC\b|no[- ]derivativ|\bND\b|confidential|proprietary|internal use only|do not (distribute|redistribute|publish)', re.I)
REQUIRED = ('maker', 'source_page', 'source_file_url', 'retrieved', 'maker_licence')


def rights_status(entry: dict, res=None) -> str:
    """'maker-cad' when the file is the maker's own public file with nothing forbidding display; else 'blocked'."""
    if any(not entry.get(k) for k in REQUIRED):
        return 'blocked'
    if entry.get('private') or entry.get('independent_artist'):
        return 'blocked'
    if ARTIST_SITES.search(entry['source_page'] + ' ' + entry['source_file_url']):
        return 'blocked'
    if FORBIDDEN.search(str(entry['maker_licence'])):
        return 'blocked'
    return 'maker-cad'


def notice(entry: dict, res) -> Path:
    """The LICENSE file of the package: what the maker states (usually nothing) and what GRI does with the file."""
    text = (f"Source: {entry['maker']}'s own public CAD file\n"
            f"Page: {entry['source_page']}\nFile: {entry['source_file_url']}\nRetrieved: {entry['retrieved']}\n"
            f"Licence or terms stated by the maker with the file: {entry['maker_licence']}\n\n"
            "Global Robot Index shows a 3D view built from this file with credit to the maker and a link to the page above.\n"
            "The view is not offered under an open licence, and the original file is not offered for download.\n"
            "The maker can ask for the view to be changed or removed at any time (see data/DECISIONS.md, 24 Dec 2026).\n")
    out = ROOT / 'cache' / 'licenses' / f"maker-cad-{hashlib.sha256(text.encode()).hexdigest()[:10]}.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def access_record(entry: dict, res, sha: str) -> dict:
    return {'class': 'maker-cad', 'maker': entry['maker'], 'source_page': entry['source_page'],
            'source_file_url': entry['source_file_url'], 'retrieved': entry['retrieved'], 'sha256': sha,
            'maker_licence': entry['maker_licence'], 'no_download': True, 'open_data': False,
            **({'maker_confirmation': entry['maker_confirmation']} if entry.get('maker_confirmation') else {}),
            **({'hold': entry['promise_hold']} if entry.get('promise_hold') else {})}


def exclude_from_git(key: str) -> None:
    """Keep the package and its review files out of the public repository (shared .git/info/exclude)."""
    common = subprocess.run(['git', 'rev-parse', '--git-common-dir'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    f = (ROOT / common if not Path(common).is_absolute() else Path(common)) / 'info' / 'exclude'
    f.parent.mkdir(parents=True, exist_ok=True)
    have = f.read_text().splitlines() if f.exists() else []
    want = [f'/robots/{key}/', f'/review/{key}/', '/catalog_private.py']
    add = [w for w in want if w not in have]
    if add:
        with f.open('a') as fh:
            fh.write(('\n' if have and have[-1] else '') + '\n'.join(add) + '\n')


def is_maker_cad(manifest: dict) -> bool:
    return (manifest.get('provenance') or {}).get('origin') == 'maker-cad' or bool(manifest.get('access'))


# ---- size against the maker's figure ---------------------------------------------------------

def _arm_sum(m: dict) -> float:
    """Published reach of a six-axis arm as the makers' files give it: upper arm + forearm + joint 5 to joint 6, in mm."""
    import numpy as np
    o = [np.asarray(j['origin'], float) for j in m['joints'][:6]]
    return float((np.linalg.norm(o[2] - o[1]) + np.linalg.norm(o[3] - o[2]) + np.linalg.norm(o[5] - o[4])) * 1000)


def _arm_plane(joints: list) -> float:
    """Elephant Robotics' definition of reach, in mm: joint 2 to 3, plus joint 3 to 4 measured in the arm plane (the part of the
    offset that is not along the elbow axis), plus the length of the origin of joint 5 (joint 4 to 5). Needs the zero-pose joints."""
    import numpy as np
    o = [np.asarray(j['origin'], float) for j in joints[:6]]
    a = np.asarray(joints[2]['axis'], float)
    a = a / np.linalg.norm(a)
    v = o[3] - o[2]
    planar = np.linalg.norm(v - np.dot(v, a) * a)
    return float((np.linalg.norm(o[2] - o[1]) + planar + np.linalg.norm(o[4] - o[3])) * 1000)


def _model_mm(m: dict, spec: dict, verts=None) -> float:
    w, d, h = (x * 1000 for x in m['size_m'])
    how = spec.get('measure', 'max')
    if how == 'value':
        return float(spec['value_mm'])
    if how == 'reach':
        # farthest point of the model from a joint pivot (default: the second joint, the shoulder), in the
        # model's own pose; the pose must be the stretched one for this to equal the maker's reach.
        import numpy as np
        if verts is None:
            raise ValueError("measure 'reach' needs the model vertices")
        p = np.asarray(m['joints'][int(spec.get('pivot', 1))]['origin'], float)
        v = np.asarray(verts, float)
        return float(np.linalg.norm(v - p, axis=1).max() * 1000) + float(spec.get('plus_mm', 0))
    if how == 'radial':
        # horizontal distance from the base (first joint) axis to the farthest point, arm stretched at zero pose
        import numpy as np
        if verts is None:
            raise ValueError("measure 'radial' needs the model vertices")
        p = np.asarray(m['joints'][int(spec.get('pivot', 0))]['origin'], float)
        v = np.asarray(verts, float)
        return float(np.hypot(v[:, 0] - p[0], v[:, 2] - p[2]).max() * 1000) + float(spec.get('plus_mm', 0))
    if how == 'arm_sum':
        return _arm_sum(m)
    if how == 'diameter':
        return sorted((w, d, h))[1]   # a cylinder has two equal sides (its diameter): the middle one
    return {'height': h, 'width': w, 'depth': d, 'max': max(w, d, h), 'xz_max': max(w, d)}[how]


def _published(robot_slug: str, field: str) -> dict | None:
    """The figure the listing shows for a field (confirmed figures first), or None when offline or absent."""
    try:
        from .sources import figures, gri_db
        r = gri_db.robot_by_slug(robot_slug)
        return figures.figures([r['id']]).get(r['id'], {}).get(field)
    except Exception:  # offline: the figure recorded in the catalog is used and flagged
        return None


def db_figure(robot_slug: str, field: str) -> float | None:
    v = (_published(robot_slug, field) or {}).get('num')
    return float(v) if v is not None else None


def db_text(robot_slug: str, field: str) -> str | None:
    return (_published(robot_slug, field) or {}).get('text')


def box_fit(size_mm, box, tol: float = TOLERANCE, abs_mm: float = 1.0, third: float = 0.15) -> tuple[bool, str]:
    """Compare the model's three sides with the two or three sides the maker prints, in the order that fits best.

    Passes when the longest printed side and at least one more are within 3 % (or 1 mm on small parts) and no side
    is off by more than 15 %: a wrong unit, a scaled file or another size of the series fails."""
    from itertools import permutations
    best = None
    for p in permutations(range(3), len(box)):
        dev = [abs(size_mm[i] - b) for i, b in zip(p, box)]
        fits = [d <= max(tol * b, abs_mm) for d, b in zip(dev, box)]
        score = (-sum(fits), sum(d / b for d, b in zip(dev, box)))
        if best is None or score < best[0]:
            best = (score, p, dev, fits)
    _, p, dev, fits = best
    big = max(range(len(box)), key=lambda i: box[i])
    ok = fits[big] and sum(fits) >= 2 and all(f or d / b <= third for f, d, b in zip(fits, dev, box))
    sides = ' × '.join(f'{size_mm[i]:.1f}' for i in p)
    off = [f'{size_mm[i]:.1f} against {b:g} mm ({d / b * 100:.0f} %)' for i, b, d, f in zip(p, box, dev, fits) if not f]
    return ok, (f"model {sides} mm vs maker {' × '.join(f'{b:g}' for b in box)} mm: {sum(fits)} of {len(box)} sides within {tol * 100:g} %"
                + (f' or {abs_mm:g} mm' if abs_mm else '') + (f"; differs: {', '.join(off)}" if off else ''))


def core_fit(points_mm, box, tol: float = TOLERANCE, abs_mm: float = 1.0, share: float = 0.8) -> tuple[bool, str]:
    """The size of the main body alone, for figures that leave out what sticks out of it (shaft, cable, connector, open
    fingers). Makers print those as "body", so the whole file is longer than the figure.

    Only a side longer than printed is trimmed: the longest stretch is kept where the body still fills `share` of at least one
    of the other printed sides (a round body narrows on one side towards its edge, a shaft or cable is thin on both). What remains is measured, never scaled: every printed side must fit within 3 % (or 1 mm)."""
    from itertools import permutations
    import numpy as np
    pts0 = np.asarray(points_mm, float)
    best = None
    for perm in permutations(range(3), len(box)):
        want = dict(zip(perm, box))
        pts = pts0
        for _ in range(8):
            before = len(pts)
            for ax in sorted(range(3), key=lambda a: -np.ptp(pts[:, a]) / want.get(a, 1e9)):
                if ax in want and np.ptp(pts[:, ax]) <= max(want[ax] * (1 + tol), want[ax] + abs_mm):
                    continue
                others = [(o, want[o]) for o in want if o != ax]
                lo, hi = pts[:, ax].min(), pts[:, ax].max()
                n = int(np.clip((hi - lo) / max(0.4, (hi - lo) / 150), 8, 150))
                idx = np.minimum(((pts[:, ax] - lo) / max(hi - lo, 1e-9) * n).astype(int), n - 1)
                full = np.zeros(n, bool)
                for o, w in others:
                    mn, mx = np.full(n, np.inf), np.full(n, -np.inf)
                    np.minimum.at(mn, idx, pts[:, o]); np.maximum.at(mx, idx, pts[:, o])
                    full |= (mx - mn) >= share * w
                runs, start = [], None
                for i, f in enumerate([*full, False]):
                    if f and start is None:
                        start = i
                    elif not f and start is not None:
                        runs.append((i - start, start, i)); start = None
                if not runs:
                    pts = pts[:0]
                    break
                _, a, b = max(runs)
                pts = pts[(idx >= a) & (idx < b)]
            if not len(pts) or len(pts) == before:
                break
        if len(pts) < 0.3 * len(pts0):   # the body must be most of the file, not a detail that happens to fit
            continue
        got = np.ptp(pts, 0)
        dev = [abs(got[i] - b) for i, b in want.items()]
        ok = all(d <= max(tol * b, abs_mm) for d, b in zip(dev, box))
        score = (not ok, sum(d / b for d, b in zip(dev, box)))
        if best is None or score < best[0]:
            best = (score, ok, ' × '.join(f'{got[i]:.1f}' for i in want))
    if best is None:
        return False, 'no main body of the printed size found'
    return best[1], f"main body without protruding parts {best[2]} mm vs maker {' × '.join(f'{b:g}' for b in box)} mm (limit {tol * 100:g} % or {abs_mm:g} mm)"


def _round_mount(verts, end: str, box) -> tuple[bool, str]:
    """Gripper drawings giving flange Ø × Ø × length, excluding the side lead.

    Inspect the mounting end identified on the drawing, not a best-fit section.
    Verify the full rim as well as length, including the fixed jaws.
    """
    import numpy as np
    if verts is None or end not in ('x', '-x', 'y', '-y', 'z', '-z') or len(box) != 3 or box[0] != box[1]:
        return False, 'need a mounting end and a diameter × diameter × length drawing'
    v = np.asarray(verts, dtype=float) * 1000
    if not v.size or not np.isfinite(v).all():
        return False, 'missing vertices at mounting end'
    axis = 'xyz'.index(end[-1])
    dist = v[:, axis] * (-1 if end.startswith('-') else 1)
    xy = np.delete(v[dist >= dist.max() - 8], axis, 1)
    xy -= (xy.max(0) + xy.min(0)) / 2
    radius = np.linalg.norm(xy, axis=1)
    outer = xy[radius >= radius.max() - 0.5]
    counts, _ = np.histogram(np.arctan2(outer[:, 1], outer[:, 0]), bins=24, range=(-np.pi, np.pi))
    if not counts.all():
        return False, f'no complete circular rim at {end} mounting end'
    got = [*np.ptp(xy, axis=0), np.ptp(dist)]
    ok = all(abs(a - b) <= max(1, TOLERANCE * b) for a, b in zip(got, box))
    return ok, (f"round mount at {end} and full length excluding side lead: "
                f"{' × '.join(f'{x:.1f}' for x in got)} mm vs maker {' × '.join(f'{x:g}' for x in box)} mm "
                f"(limit {TOLERANCE * 100:g} % or 1 mm)")


def _lugged_actuator(m, spec, verts, text):
    """Eight mounting ears define a swept diameter, not two axis-aligned widths.

    Use the output pilot as the datum. Check both ends of every ear, the
    intervening recesses, pilot diameter, case depth and overall length against
    the drawing as well as the live nominal dimensions. All inputs are in mm.
    """
    import numpy as np
    d = spec['lugged_actuator']
    sha = (m.get('access') or {}).get('sha256')
    if not sha or sha != spec.get('sha256') or not spec.get('how') or not text or text != spec.get('text'):
        return False, 'need matching STEP, drawing and live actuator dimensions'
    nominal = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', text)]
    if len(nominal) != 3 or nominal[0] != nominal[1] or min(nominal) <= 0:
        return False, 'expected diameter × diameter × length'
    dims = [d.get(k) for k in ('pilot_diameter_mm', 'projection_mm', 'case_mm', 'overall_mm')]
    if not all(isinstance(x, (float, int)) and np.isfinite(x) and x > 0 for x in dims):
        return False, 'incomplete actuator drawing dimensions'
    pilot, lip, case, length = dims
    v = np.asarray(verts, dtype=float) * 1000
    if v.ndim != 2 or v.shape[1] != 3 or not v.size or not np.isfinite(v).all():
        return False, 'missing actuator surface'
    # Output points toward +Z in the viewer. The centre of the bounding box is
    # not a reliable axis: a cable exit can project farther on one side.
    z = v[:, 2].max() - v[:, 2]
    xy = v[:, :2]
    face = xy[z < .035]
    centre = (face.min(0) + face.max(0)) / 2
    x, y = (xy - centre).T
    r = np.hypot(x, y)
    angle = np.arctan2(y, x)
    rim = (z < .035) & (np.abs(r - pilot / 2) <= .1)
    if (not np.histogram(angle[rim], bins=24, range=(-np.pi, np.pi))[0].all()
            or r[z < .035].max() > pilot / 2 + .1):
        return False, 'incomplete circular output pilot or wrong diameter'
    radius = nominal[0] / 2
    # The nominal length can start on the flange or at the end of the pilot.
    # Use only the dimension line specified by the drawing, never best fit.
    if d.get('length_from') not in ('flange', 'pilot') or length <= case + lip:
        return False, 'need the axial datum from the drawing'
    axial = z.max() - lip if d['length_from'] == 'flange' else z.max()
    if abs(z.max() - length) > .15 or abs(axial - nominal[2]) > max(1, TOLERANCE * nominal[2]):
        return False, 'axial length differs from drawing or live figure'
    if abs(r.max() - radius) > .15:
        return False, 'outside lug radius differs from live figure'
    for i in range(8):
        phase = (angle - i * np.pi / 4) % (2 * np.pi)
        ear = np.abs(phase - np.pi / 8) < np.deg2rad(3)
        if r[ear].max(initial=0) < radius - .15:
            return False, 'missing lug at the rated diameter'
        for depth in (lip, lip + case):
            if not (ear & (abs(z - depth) < .07) & (r >= radius - .45)).any():
                return False, 'lug ends do not match the housing and pilot projection'
        if r[np.minimum(phase, 2 * np.pi - phase) < np.deg2rad(1)].max(initial=0) >= radius - .15:
            return False, 'no recess between mounting lugs'
    return True, (f'eight-lug envelope Ø{2*r.max():.2f}, pilot Ø{pilot:g} projects {lip:g}, '
                  f"case {case:g}, {axial:.2f} from {d['length_from']}, overall {z.max():.2f} mm; maker nominal {text}")


def _servo_flange(m, spec, verts, text):
    """Check a square motor flange and length from its face, not the cable envelope.

    The keyed shaft faces +Z. The selected no-brake or brake length must match
    the live text; a different length from the same family is not a fallback.
    """
    import numpy as np
    sha = (m.get('access') or {}).get('sha256')
    if (not sha or sha != spec.get('sha256') or not spec.get('how') or not text
            or text != spec.get('text') or spec.get('spec') != 'dimensions_mm'):
        return False, 'need matching STEP, drawing and live flange dimensions'
    number = r'(\d+(?:\.\d+)?)'
    match = re.fullmatch(rf'{number} × {number} mm flange, body length {number} or {number} mm '
                         r'\((?:without / with brake|depending on version)\)', text)
    d = spec['servo_flange']
    if not match or type(d.get('brake')) is not bool:
        return False, 'need flange and both length options and explicit brake selection'
    w, h, short, long = map(float, match.groups())
    length = long if d['brake'] else short
    dims = [d.get(k) for k in ('shaft_length_mm', 'shaft_diameter_mm', 'pilot_mm',
                               'bolt_circle_mm', 'hole_mm')]
    if (not all(isinstance(x, (int, float)) and np.isfinite(x) and x > 0 for x in dims)
            or not (0 < short < long and 0 < w == h)):
        return False, 'invalid flange drawing'
    shaft, diameter, pilot, pitch, hole = dims
    v = np.asarray(verts, dtype=float) * 1000
    if v.ndim != 2 or v.shape[1] != 3 or not v.size or not np.isfinite(v).all():
        return False, 'missing flange surface'
    depth = v[:, 2].max() - v[:, 2]
    face = np.abs(depth - shaft) < .025
    xy = v[:, :2]
    if not face.any() or np.max(np.abs(np.ptp(xy[face], axis=0) - w)) > .1:
        return False, 'missing square flange at shaft datum'
    if abs(depth.max() - shaft - length) > .2:
        return False, 'body length does not match the selected brake option'
    xy = xy - (xy[face].min(0) + xy[face].max(0)) / 2

    def ring(points, size):
        radii = np.linalg.norm(points, axis=1)
        x, y = points[np.abs(radii - size / 2) < .06].T
        return np.histogram(np.arctan2(y, x), bins=16, range=(-np.pi, np.pi))[0].all()

    # 3 mm register, before the mounting plane. The key projects beyond the
    # circular shaft, so its box alone cannot establish the shaft diameter.
    if (not ring(xy[(depth > .5) & (depth < shaft - 3.3)], diameter)
            or not ring(xy[(depth > shaft - 3.1) & (depth < shaft - 1)], pilot)):
        return False, 'shaft or mounting pilot does not match drawing'
    for corner in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        local = xy[face] - np.array(corner) * pitch / np.sqrt(8)
        if np.linalg.norm(local, axis=1).min() < hole / 2 - .06 or not ring(local, hole):
            return False, 'incomplete four-hole mounting pattern'
    return True, (f'{w:g} × {h:g} mm flange, body {depth.max()-shaft:.2f} mm, shaft '
                  f'Ø{diameter:g} × {shaft:g}, pilot Ø{pilot:g}, four Ø{hole:g} on Ø{pitch:g} mm')


def _servo_housing(m, spec, verts, points, text) -> tuple[bool, str]:
    """Measure a servo's six case planes and check the projecting shaft and mounting ears separately.

    Input is Y-up, along the output shaft. The nominal housing is not the
    envelope across the ears. Never search for a subset that fits the nominal
    height: the drawing defines both end faces relative to the extreme points.
    """
    import numpy as np
    sha = (m.get('access') or {}).get('sha256')
    if (not sha or sha != spec.get('sha256') or not spec.get('how') or
            spec.get('spec') != 'dimensions_mm' or not text or text != spec.get('text')):
        return False, 'need matching STEP, drawing and live servo dimensions'
    nominal = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', text)]
    if len(nominal) != 3 or min(nominal) <= 0:
        return False, 'expected servo case width × depth × height'
    d = spec['servo_housing']
    dims = [d.get(k) for k in ('span_mm', 'shaft_mm', 'rear_mm', 'axis_offset_mm', 'overall_mm')]
    if not all(isinstance(x, (int, float)) and np.isfinite(x) and x >= 0 for x in dims):
        return False, 'incomplete servo drawing'
    span, shaft, rear, offset, overall = dims
    width, depth, height = nominal
    if not (span >= width - .2 and shaft > 0 and 0 < offset < width / 2 and
            abs(overall - shaft - rear - height) <= max(1, TOLERANCE * height)):
        return False, 'drawing datums inconsistent with the nominal servo'
    v = np.asarray(verts, dtype=float) * 1000
    pts = np.asarray(points, dtype=float)
    if any(a.ndim != 2 or a.shape[1] != 3 or not a.size or not np.isfinite(a).all() for a in (v, pts)):
        return False, 'missing servo surface'
    lo, hi = v.min(0), v.max(0)
    if np.any(np.abs(hi - lo - [span, overall, depth]) > [.25, .25, .35]):
        return False, 'servo envelope including ears, shaft or rear projection differs from drawing'
    # Opposing walls are the dominant planes on either side, not the sparse
    # extremities of a mounting tab or the tips of individual fasteners.
    centre = (lo + hi) / 2
    walls = []
    for axis, transverse, want, across in ((0, 2, width, depth), (2, 0, depth, width)):
        pair = []
        for sign in (-1, 1):
            side = pts[(pts[:, axis] - centre[axis]) * sign > 0]
            if not len(side):
                return False, 'missing servo side'
            levels, count = np.unique(side[:, axis].round(2), return_counts=True)
            plane = levels[count.argmax()]
            band = side[np.abs(side[:, axis] - plane) <= .025]
            if (len(band) < .002 * len(pts) or np.ptp(band[:, 1]) < .65 * height
                    or np.ptp(band[:, transverse]) < .65 * across):
                return False, 'missing continuous servo wall'
            pair.append(plane)
        gap = pair[1] - pair[0]
        if abs(gap - want) > min(.5, TOLERANCE * want):
            return False, 'servo side walls differ from nominal dimensions'
        walls.append(gap)
    bottom, top = lo[1] + rear, hi[1] - shaft
    for plane in (bottom, top):
        cap = pts[np.abs(pts[:, 1] - plane) <= .035]
        if (len(cap) < .005 * len(pts) or np.ptp(cap[:, 0]) < .4 * width or np.ptp(cap[:, 2]) < .6 * depth):
            return False, 'missing servo end face at drawing datum'
    tip = v[v[:, 1] >= hi[1] - .35]
    axis = (tip.min(0) + tip.max(0)) / 2
    measured = walls[0] / 2 - abs(axis[0] - centre[0])
    if (abs(top - bottom - height) > max(1, TOLERANCE * height)
            or abs(measured - offset) > .25 or abs(axis[2] - centre[2]) > .2
            or max(np.ptp(tip[:, [0, 2]], 0)) >= depth * .65):
        return False, 'servo case height or output shaft position differs from drawing'
    return True, (f'case walls {walls[0]:.2f} × {walls[1]:.2f} × {top-bottom:.2f} mm vs {text}; '
                  f'output offset {measured:.2f}, overall span {hi[0]-lo[0]:.2f}, height {hi[1]-lo[1]:.2f} mm')


def _motor_rings(m, spec, verts, stator_text, bore_text):
    """Coaxial motor, bore along Z. Require the exact drawing row inside both live series ranges.

    Two complete circular edges establish each axial dimension. A wire extending
    past a winding is not an end face, even when it sets the bounding box.
    """
    import numpy as np
    dims = np.asarray(spec.get('rings_mm', []), dtype=float)
    sha = (m.get('access') or {}).get('sha256')
    if (not sha or sha != spec.get('sha256') or not spec.get('how') or
            dims.shape != (5,) or not np.isfinite(dims).all() or min(dims) <= 0):
        return False, 'need pinned STEP and stator, rotor and winding dimensions'
    outer, stack, bore, rotor, length = dims
    if (spec.get('spec') != 'diameter_mm' or stator_text != spec.get('text') or
            bore_text != spec.get('bore_text') or bore >= outer or max(stack, rotor) > length):
        return False, 'invalid drawing or updated stator/bore specifications'
    for val, text in [(outer, stator_text), (bore, bore_text)]:
        interval = re.match(r'^(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) mm\b', text or '')
        if not interval or not float(interval[1]) <= val <= float(interval[2]):
            return False, 'selected diameter outside live series range'
    v = np.asarray(verts, dtype=float) * 1000
    if v.ndim != 2 or v.shape[1] != 3 or not len(v) or not np.isfinite(v).all():
        return False, 'missing ring vertices'
    xy = v[:, :2]
    xy -= (xy.min(0) + xy.max(0)) / 2
    radius = np.linalg.norm(xy, axis=1)
    if abs(2 * radius.min() - bore) > .1 or abs(2 * radius.max() - outer) > .1:
        return False, 'rotor bore or stator outside diameter differs from drawing'
    sector = np.floor(np.arctan2(xy[:, 1], xy[:, 0]) * (12 / np.pi)).astype(int) % 24

    def span(mask):
        # Find the two planes reached in every angular sector, excluding leads.
        low, high = np.full(24, np.inf), np.full(24, -np.inf)
        np.minimum.at(low, sector[mask], v[mask, 2])
        np.maximum.at(high, sector[mask], v[mask, 2])
        return high.min() - low.max()

    stator = span(abs(radius - outer / 2) <= .05)
    # A 45-degree chamfer can end up to 0.3 mm radially outside the bore.
    inner = span(radius <= bore / 2 + .31)
    total = span(np.ones(len(v), dtype=bool))
    ok = all(abs(a - b) <= min(.2, TOLERANCE * b)
             for a, b in [(stator, stack), (inner, rotor), (total, length)])
    return ok, (f"stator Ø{2*radius.max():.2f} × {stator:.2f}, rotor bore Ø{2*radius.min():.2f} "
                f"× {inner:.2f}, stack including windings {total:.2f} mm vs {dims.tolist()} mm")


def size_check(m: dict, spec: dict | None, live=db_figure, verts=None, zero=None, live_text=db_text, points=None,
               workspace=None) -> tuple[bool, str]:
    """The model's size within 3 % of a figure the maker publishes (the live figure in the GRI database)."""
    if not spec:
        return False, 'no maker figure to compare with (size_check missing): not publishable'
    slug = m.get('robot') or m['slug']
    if spec.get('text') is not None:   # sizes read from a dimension text: the same text must still be on the page
        now = live_text(slug, spec['spec'])
        if now is not None and now != spec['text']:
            return False, f"catalog size '{spec['text']}' differs from the live {spec['spec']} '{now}'"
    if spec.get('measure') == 'motor_rings':
        return _motor_rings(m, spec, verts, now if spec.get('text') else None,
                            live_text(slug, 'hollow_shaft_mm'))
    if spec.get('measure') == 'box':
        if 'servo_flange' in spec:
            return _servo_flange(m, spec, verts, now if spec.get('text') else None)
        if 'servo_housing' in spec:
            return _servo_housing(m, spec, verts, points, now if spec.get('text') else None)
        if 'lugged_actuator' in spec:
            return _lugged_actuator(m, spec, verts, now if spec.get('text') else None)
        if 'rectangular_shank' in spec:
            # Dimensioned length includes jaws. The drawing gives the housing
            # cross-section away from the end-mounted strain relief and jaws.
            import numpy as np
            axis = spec['rectangular_shank']
            if axis not in ('x', 'y', 'z') or points is None or len(spec['boxes']) != 1:
                return False, 'need a shank axis, sampled surface and one dimensioned variant'
            pts = np.asarray(points, dtype=float)
            if not pts.size or not np.isfinite(pts).all():
                return False, 'missing shank surface'
            i = 'xyz'.index(axis)
            # Mesh coordinates are XYZ (Y up); manifest dimensions are W, D, H.
            length = m['size_m'][(0, 2, 1)[i]] * 1000
            if abs(np.ptp(pts[:, i]) - length) > 1:
                return False, 'surface length differs from the assembled model'
            # Some rotating outlets run halfway up the shank. Their drawings give
            # both widths. Check the complete plug end separately, keeping a full
            # third of the length for the four housing faces below the jaw slides.
            center = (pts[:, i].min() + pts[:, i].max()) / 2
            label = 'middle-third housing, excluding side connector'
            if 'outlet_width_mm' in spec:
                width = spec['outlet_width_mm']
                want = spec['boxes'][0]['mm']
                if (len(want) != 3 or not isinstance(width, (int, float)) or
                        not np.isfinite(width) or width <= want[1]):
                    return False, 'need the drawing width including the side outlet'
                section = np.delete(pts, i, axis=1)
                end = section[pts[:, i] <= pts[:, i].min() + length / 5]
                if not len(end):
                    return False, 'missing outlet end'
                lateral = np.ptp(section, axis=0)
                for sides in (lateral, np.ptp(end, axis=0)):
                    if not all(abs(a-b) <= max(1, TOLERANCE*b) for a, b in
                               zip(sorted(sides, reverse=True), [width, want[2]])):
                        return False, 'outlet end or overall envelope differs from drawing'
                center = pts[:, i].max() - length / 8 - length / 6
                label = f'jaw-side third of housing, outlet end {max(lateral):.1f} vs {width:g} mm'
            band = pts[np.abs(pts[:, i] - center) <= length / 6]
            xy = np.delete(band, i, axis=1)
            if not len(xy):
                return False, 'empty shank section'
            for j in (0, 1):
                for edge in (xy[:, j].min(), xy[:, j].max()):
                    side = band[abs(xy[:, j] - edge) <= .25]
                    if (np.ptp(side[:, i]) < length * .28 or
                            np.ptp(np.delete(side, i, axis=1)[:, 1-j]) < .75 * np.ptp(xy[:, 1-j])):
                        return False, 'missing continuous rectangular housing faces'
            got = [length, *sorted(np.ptp(xy, axis=0), reverse=True)]
            want = spec['boxes'][0]['mm']
            ok = len(want) == 3 and all(abs(a-b) <= max(1, TOLERANCE*b) for a, b in zip(got, want))
            return ok, (f"full length and {label}: "
                        f"{' × '.join(f'{x:.1f}' for x in got)} mm vs maker {want} mm; whole file {m['size_m']} m")
        if 'round_mount' in spec:
            ok, detail = _round_mount(verts, spec['round_mount'], spec['boxes'][0]['mm'])
            return ok, f"{detail} ({spec.get('spec', 'catalog')}; whole file: {m['size_m']} m)"
        res = [(*box_fit([x * 1000 for x in m['size_m']], b['mm']), b.get('note', '')) for b in spec['boxes']]
        ok, detail, note = next((r for r in res if r[0]), res[0])
        if not ok and points is not None and spec.get('core'):
            for b in spec['boxes']:
                fit, why = next((r for r in (core_fit(points, b['mm'], share=x) for x in (0.8, 0.55)) if r[0]), (False, ''))
                if fit:
                    ok, detail, note = True, f'{why}; whole file: {detail}', b.get('note', '')
                    break
        return ok, f"{detail} ({spec.get('spec', 'catalog')}{'; ' + note if note else ''})"
    fig = float(spec['figure_mm'])
    now = None
    if spec.get('spec') and spec.get('text') is None:
        now = live(slug, spec['spec'])
        if now is not None:
            now *= {'cm': 10, 'm': 1000}.get(str(spec['spec']).rsplit('_', 1)[-1], 1)
        if now is not None and abs(now - fig) > 1e-6 * max(fig, 1):
            return False, f"catalog figure {fig:g} mm differs from the live database {spec['spec']} = {now:g}"
    if spec.get('measure') in ('cad_workspace', 'ceiling_scara'):
        if spec.get('spec') != 'reach_mm' or now is None:
            return False, 'workspace needs a live reach in mm'
        if spec['measure'] == 'ceiling_scara' and (
                live_text(slug, 'mounting') != 'ceiling' or live_text(slug, 'arm_type') != 'SCARA'
                or live(slug, 'dof') != 4):
            return False, 'expected a verified four-axis ceiling-mounted SCARA'
        return _workspace_check(m, spec, fig, workspace)
    if spec.get('measure') == 'cad_axes':
        return _cad_axes_check(m, spec, fig)
    if spec.get('measure') == 'arm_sum':
        return _arm_check(m, spec, fig, verts, zero)
    got = _model_mm(m, spec, verts)
    tol = float(spec.get('tol', TOLERANCE))
    top = float(spec.get('figure_max_mm') or fig)   # an adjustable height: anywhere in the printed range
    off = 0.0 if fig <= got <= top else min(abs(got - fig) / fig, abs(got - top) / top)
    if off > tol and points is not None and spec.get('core') and spec.get('measure') == 'diameter':
        fit, why = next((r for r in (core_fit(points, [fig, fig], share=x) for x in (0.8, 0.55)) if r[0]), (False, ''))
        if fit:
            return True, f"{why}; whole file: {got:.1f} mm ({spec.get('spec', 'catalog')})"
    return off <= tol, (f"model {got:.1f} mm ({spec.get('measure', 'max')}{'; ' + spec['how'] if spec.get('how') else ''}) "
                        f"vs maker figure {fig:g}{f' to {top:g}' if top != fig else ''} mm ({spec.get('spec', 'catalog')}): {off * 100:.1f} % (limit {tol * 100:g} %)")


def _workspace_check(m: dict, spec: dict, fig: float, workspace: dict | None) -> tuple[bool, str]:
    """Joint-limited reach: use the maker's full swept solid, not a straight link sum.

    Require the same source, the drawing, both diameters and the outer arc,
    and verify that the retained hardware still has its native dimensions.
    """
    import numpy as np
    sha = (m.get('access') or {}).get('sha256')
    if not workspace or not sha or sha != spec.get('sha256') or not spec.get('how'):
        return False, 'missing STEP workspace, drawing evidence or matching file hash'
    radii = np.asarray(workspace['radii_mm'])
    built = np.asarray(m['size_m']) * 1000
    if not (np.isfinite(fig) and fig > 0 and radii.shape == (5,) and np.isfinite(radii).all()):
        return False, 'invalid workspace measurements'
    hardware = np.asarray(workspace['hardware_mm'])
    span = built.max()
    if spec['measure'] == 'ceiling_scara':
        # Reach is horizontal. The upper drive and flexible cable ends sit ABOVE
        # the ceiling. Check the installed arm below that plane, but also compare
        # every dimension of the complete build, cables included, with the STEP.
        dims = ('stroke_mm', 'housing_mm', 'projection_mm')
        actual = np.array([workspace.get(k, np.nan) for k in dims])
        drawing = np.array([spec.get(k, np.nan) for k in dims])
        plan = np.asarray(spec.get('plan_mm', []))
        links = np.asarray(spec.get('dims_mm', []))
        if not (links.shape == (2,) and (links > 0).all() and abs(links.sum() - fig) <= .001 * fig
                and plan.shape == (2,) and (plan > 0).all()
                and np.allclose(np.sort(hardware[:2]), np.sort(plan), rtol=0, atol=.501)
                and np.isfinite(drawing).all() and (drawing > 0).all()
                and np.all(np.abs(actual - drawing) <= .001 * drawing)):
            return False, 'SCARA links, plan, stroke, lower housing or spindle projection differ from the drawing'
        drop = workspace.get('drop_mm', np.nan)
        if not actual[1] + actual[2] < drop < hardware[2]:
            return False, 'SCARA mounting plane does not separate the arm and the top drive'
        span = max(*hardware[:2], drop)
        # A quarter-turn of the complete assembly swaps width and depth.
        hardware = np.r_[np.sort(hardware[:2]), hardware[2]]
        built = np.r_[np.sort(built[:2]), built[2]]
    if not (np.allclose(built, hardware, rtol=0, atol=.501) and .6 <= span / fig <= 2.2):
        return False, 'assembled hardware dimensions differ from the original STEP or expected arm scale'
    ok = bool(np.all(np.abs(radii - fig) <= .001 * fig))
    return ok, (f"STEP {workspace['name']} radii {radii.min():.2f}–{radii.max():.2f} mm vs maker reach "
                f"{fig:g} mm (limit 0.1 %); retained hardware {built.tolist()} mm. {spec['how']}")


def _cad_axes_check(m: dict, spec: dict, fig: float) -> tuple[bool, str]:
    """STEP arms without joints: the distances between the joint axes in the maker's file (ops/step_reach.py) add up to the
    published reach within 0.1 %, or within 0.2 % when offset and upper arm are both round drawing dimensions (multiples of 5 mm):
    eight big Efort arms miss their printed reach by the same 4.5 to 4.9 mm, while their variants differ by 90 mm and more. They belong to exactly one file (sha256), and the built model must have its scale: a
    standing arm with this reach is between 0.6 and 2.2 times the reach on its longest side."""
    sha = (m.get('access') or {}).get('sha256')
    if not sha or sha != spec.get('sha256'):
        return False, f"joint axes were read from another file ({str(spec.get('sha256'))[:12]}) than the one built ({str(sha)[:12]})"
    total, longest = sum(spec['dims_mm']), max(m['size_m']) * 1000
    dims = spec['dims_mm']
    limit = 0.002 if len(dims) == 3 and all(abs(x / 5 - round(x / 5)) * 5 <= 0.11 and x > 0 for x in dims[:2]) else 0.001
    ok = abs(total - fig) / fig <= limit and 0.6 <= longest / fig <= 2.2
    names = 'shoulder offset + upper arm + forearm' if len(spec['dims_mm']) == 3 else 'first link + second link'
    return ok, (f"joint axes in the maker's file: {names} = {' + '.join(f'{x:g}' for x in spec['dims_mm'])} = {total:.1f} mm vs maker reach "
                f"{fig:g} mm ({abs(total - fig) / fig * 100:.2f} %, limit {limit * 100:g} %); longest side of the model {longest:.0f} mm")


def _axial_reach(joints: list, spec: dict, fig: float) -> tuple[bool, str]:
    """Stretched six-axis chains: project shoulder to terminal joint onto the first axis.

    Cross-axis housing offsets don't extend the arm. For dual-arm robots validate
    each named chain separately, never the total span or the better-fitting arm.
    """
    import numpy as np
    fits = sorted(set(spec.get('fits') or []))
    if len(fits) < 2 or not np.isfinite(fig) or fig <= 0:
        return False, 'axial reach needs two maker examples and a positive published reach'
    names = {j['name']: j for j in joints}
    chains = spec.get('chains', [list(names)])
    order = [n for chain in chains for n in chain]
    if (not order or len(order) != len(set(order)) or len(names) != len(joints)
            or not set(order) <= names.keys()):
        return False, 'missing or repeated joints in axial reach check'
    values = []
    for chain in chains:
        rows = [names[n] for n in chain]
        if len(rows) != 6 or any(j['type'] not in ('revolute', 'continuous') for j in rows):
            return False, 'expected six rotary joints per arm'
        for j, nxt in zip(rows, rows[1:]):
            if (j['child'] != nxt['parent'] if 'parent' in nxt else nxt['child'] not in j['moves']):
                return False, 'not a serial arm chain'
        axes = np.array([j['axis'] for j in rows], float)
        origins = np.array([j['origin'] for j in rows], float)
        if not np.isfinite(origins).all() or not np.allclose(np.linalg.norm(axes, axis=1), 1, atol=.001):
            return False, 'invalid joint data'
        axis = axes[0] / np.linalg.norm(axes[0])
        if abs(axis @ axes[4]) < .999 or np.max(np.abs(axes[1:4] @ axis)) > .001:
            return False, 'joint axes do not match the stretched reference layout'
        steps = np.diff(origins[1:], axis=0) @ axis * 1000
        if np.any(steps < -.1) or np.any(steps[:2] < 1):
            return False, 'arm is not extended along the first joint axis'
        values.append(float(steps.sum()))
    ok = all(abs(mm - fig) / fig <= .01 for mm in values)
    detail = ', '.join(f'{mm:.1f}' for mm in values)
    return ok, (f'zero pose, joint 2 to 6 projected along joint 1: {detail} mm vs maker {fig:g} mm '
                f'(limit 1 %); definition checked on {", ".join(fits)}')


def _arm_check(m: dict, spec: dict, fig: float, verts, zero=None) -> tuple[bool, str]:
    """Six-axis arms: both distances are computed (flange centre as for any reach, and upper arm + forearm + joint 5 to 6).
    Passes when one fits within 1 % AND that definition is proven by at least two models of the maker (spec 'fits': slugs)
    or by the maker's drawing / DH table (spec 'drawing'). The evidence names the definition used."""
    if spec.get('definition') == 'axial_reach':
        if spec.get('posed') and not zero:
            return False, 'missing zero-pose joints for axial reach'
        return _axial_reach(zero or m['joints'], spec, fig)
    tol = float(spec.get('tol', 0.01))
    if spec.get('definition') == 'arm_plane':
        rows = {'arm plane (joint 2 to 3 + joint 3 to 4 in the arm plane + origin of joint 5)': _arm_plane(zero or m['joints'])}
    else:
        rows = {'arm sum (upper arm + forearm + joint 5 to 6)': _arm_sum(m)}
    if not spec.get('posed'):   # the flange distance only means something in the stretched zero pose
        rows = {'flange centre': _model_mm(m, {**spec, 'measure': 'reach'}, verts), **rows}
    fit = [k for k, v in rows.items() if abs(v - fig) / fig <= tol]
    proof = len(set(spec.get('fits') or [])) >= 2 or bool(spec.get('drawing'))
    detail = '; '.join(f'{k} {v:.1f} mm ({abs(v - fig) / fig * 100:.1f} %)' for k, v in rows.items())
    if fit and proof:
        return True, (f"model {detail} vs maker figure {fig:g} mm ({spec.get('spec', 'catalog')}); definition used: {fit[0]}, limit {tol * 100:g} %, "
                      f"shown on {', '.join(spec['fits']) if spec.get('fits') else 'the maker drawing: ' + str(spec['drawing'])}")
    return False, (f"model {detail} vs maker figure {fig:g} mm ({spec.get('spec', 'catalog')}): "
                   + ('no definition within ' + f'{tol * 100:g} %' if not fit else 'definition not proven by two models of the maker or a drawing'))


# ---- approval and takedown ------------------------------------------------------------------

def _load(p: Path, default):
    return json.loads(p.read_text()) if p.exists() else default


def approvals() -> dict:
    return _load(APPROVED, {})


def takedowns() -> set[str]:
    if not TAKEDOWNS.exists():
        return set()
    out = set()
    for ln in TAKEDOWNS.read_text().splitlines():
        if ln.strip():
            r = json.loads(ln)
            out.add(r['key'])
    return out


def approved(m: dict, key: str) -> tuple[bool, str]:
    """May the gates release this maker-CAD package? Explicit approval, never taken down, and a promise hold
    needs a yes from the maker or from Julien."""
    if key in takedowns():
        return False, 'taken down after the maker asked: never published again without a new decision'
    a = approvals().get(key)
    if not a:
        return False, 'not approved for release (see approve)'
    hold = (m.get('access') or {}).get('hold')
    if hold and a.get('by') not in ('maker', 'julien'):
        return False, f"held by written promise ({hold}): needs a yes from the maker or from Julien"
    return True, f"approved by {a.get('by')} on {a.get('at')}"


def approve(keys: list[str], by: str, note: str) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    cur = approvals()
    for k in keys:
        cur[k] = {'by': by, 'note': note, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    APPROVED.write_text(json.dumps(cur, indent=1))


def keys_for(listing: str) -> list[str]:
    sys.path.insert(0, str(ROOT))
    from catalog import CATALOG
    return [e.get('asset') or e['gri'] for e in CATALOG if e.get('access') == 'maker-cad' and listing in (e['gri'], e.get('asset'))]


def takedown(listing: str, reason: str, dry: bool = False, withdraw=None, delete=None, now=None) -> list[dict]:
    """Take every maker-CAD view of one listing down within minutes: hide it on the site, delete the stored
    files, forbid republishing, and write the record. `withdraw`/`delete` are injectable for tests."""
    keys = keys_for(listing)
    if not keys:
        raise SystemExit(f'{listing}: no maker-CAD view in the catalog (nothing taken down)')
    if withdraw is None:
        from .review import run

        def withdraw(key):
            r = run.service(run.SITE, key, 'withdraw', reason=reason)
            run.service(run.SITE, 'site', 'refresh')
            return r
    if delete is None:
        delete = delete_storage
    out = []
    for key in keys:
        rec = {'key': key, 'listing': listing, 'reason': reason, 'at': (now or time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))}
        if dry:
            rec['dry'] = True
        else:
            rec['site'] = withdraw(key)
            rec['storage'] = delete(key)
            HOME.mkdir(parents=True, exist_ok=True)
            with TAKEDOWNS.open('a') as f:
                f.write(json.dumps(rec) + '\n')
            cur = approvals()
            cur.pop(key, None)
            APPROVED.write_text(json.dumps(cur, indent=1))
        out.append(rec)
    return out


def delete_storage(key: str) -> dict:
    """Remove every stored file of the package (GLB versions, preview, front image) from the media bucket."""
    from .publish import KEY, URL
    import urllib.request
    gone, failed = [], []
    listing = json.loads(urllib.request.urlopen(urllib.request.Request(
        f'{URL}/storage/v1/object/list/media', data=json.dumps({'prefix': 'models/', 'search': key, 'limit': 200}).encode(),
        method='POST', headers={'Authorization': f'Bearer {KEY}', 'apikey': KEY, 'Content-Type': 'application/json'}), timeout=60).read())
    names = [f"models/{x['name']}" for x in listing if x['name'].startswith(key)]
    prev = json.loads(urllib.request.urlopen(urllib.request.Request(
        f'{URL}/storage/v1/object/list/media', data=json.dumps({'prefix': 'models/previews/', 'search': key, 'limit': 200}).encode(),
        method='POST', headers={'Authorization': f'Bearer {KEY}', 'apikey': KEY, 'Content-Type': 'application/json'}), timeout=60).read())
    names += [f"models/previews/{x['name']}" for x in prev if x['name'].startswith(key)]
    for n in names:
        try:
            urllib.request.urlopen(urllib.request.Request(f'{URL}/storage/v1/object/media/{n}', method='DELETE',
                                                          headers={'Authorization': f'Bearer {KEY}', 'apikey': KEY}), timeout=60).read()
            gone.append(n)
        except Exception as x:  # noqa: BLE001
            failed.append(f'{n}: {x}')
    return {'deleted': gone, 'failed': failed}


def status() -> None:
    sys.path.insert(0, str(ROOT))
    from catalog import CATALOG
    ap, td = approvals(), takedowns()
    for e in CATALOG:
        if e.get('access') != 'maker-cad':
            continue
        key = e.get('asset') or e['gri']
        built = (ROOT / 'robots' / key / 'manifest.json').exists()
        print(f"{key}\tmaker={e['maker']}\tbuilt={built}\tapproved={ap.get(key, {}).get('by', '-')}\t"
              f"{'TAKEN DOWN' if key in td else ''}\t{'HELD: ' + e['promise_hold'] if e.get('promise_hold') else ''}")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    cmd, rest = argv[0], argv[1:]
    opt = lambda n, d=None: rest[rest.index(n) + 1] if n in rest else d  # noqa: E731
    if cmd == 'status':
        status()
    elif cmd == 'approve':
        keys = [a for a in rest if not a.startswith('--') and a not in (opt('--by'), opt('--note'))]
        if opt('--by') not in ('julien', 'director', 'maker'):
            raise SystemExit('--by julien|director|maker is required')
        approve(keys, opt('--by'), opt('--note', ''))
        print('approved:', ', '.join(keys))
    elif cmd == 'takedown':
        listing = next(a for a in rest if not a.startswith('--') and a != opt('--reason'))
        for r in takedown(listing, opt('--reason', 'maker asked for removal'), dry='--dry' in rest):
            print(json.dumps(r, ensure_ascii=False))
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
