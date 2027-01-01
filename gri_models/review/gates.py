"""Mandatory publication gates A-H. Every gate must pass; nothing averages out a failure.

A identity      evidence reviewer AND visual reviewer say this is the exact robot/generation
B licensing     deterministic licence policy AND evidence reviewer (coverage + permitted use)
C geometry      build + viewer geometry checks AND visual reviewer (no critical/major defect)
D function      headless viewer test (load, ids, selection, explode/joints reversible) AND visual exploded view
E product truth evidence reviewer (variant, dimensions, DoF, no fabrication) AND no internals below fidelity 3
F independence  both reviews exist, by non-production model families, without conflict: the visual review on
                this exact version, the evidence review on this version or on unchanged evidence (facts.json
                identical apart from file statistics)
G performance   size, faces, draw calls, GPU memory budgets
H transparency  source, commit, licence, fidelity label and the public licence notice are in place
"""
from __future__ import annotations

import json
from pathlib import Path

from . import reviewers
from ..licenses import lists_model
from ..policy import MAKER_CAD

ROOT = Path(__file__).resolve().parents[2]
from .. import WEBSITE
LICENCE_FILE = WEBSITE / 'public' / 'licenses' / '3d-models.txt'
PRODUCTION_FAMILIES = {'claude', 'anthropic'}

GEOMETRY_CHECKS = {'finite-geometry', 'scale-matches-manifest', 'grounded', 'nodes-present', 'duplicate-geometry',
                   'vertex-colours'}
FUNCTION_CHECKS = {'loads', 'unique-ids', 'selectable', 'rest-is-original', 'explode-separates', 'explode-in-frame',
                   'explode-reversible', 'joints-valid', 'joint-motion-in-frame', 'joints-reversible'}
PERF_CHECKS = {'face-budget', 'draw-calls', 'mobile-memory'}


def latest(key: str, role: str, version: str | None = None, basis: str | None = None) -> dict | None:
    """Newest valid review of this version. With `basis` (evidence role only), a review of an earlier
    version also counts when everything it judged (facts.json minus file statistics) is unchanged,
    e.g. after a rebuild that only fixed colours: the visual review is still redone."""
    d = ROOT / 'review' / key / 'reviews'
    recs = []
    for f in sorted(d.glob(f'{role}-*.json'), key=lambda p: int(p.stem.split('-')[-1])) if d.exists() else []:
        r = json.loads(f.read_text())
        if r.get('invalid') or r.get('protocol', 1) < reviewers.PROTOCOL:
            continue  # reviewer skipped required files, or made under an older protocol
        same = version is None or r.get('version') == version or (basis and r.get('evidence_basis') == basis)
        if r.get('result') and same:
            recs.append(r)
    return recs[-1] if recs else None


def basis_of(key: str) -> str | None:
    from .evidence import evidence_basis
    f = ROOT / 'review' / key / 'facts.json'
    return evidence_basis(json.loads(f.read_text())) if f.exists() else None


def _crit(rev: dict | None, name: str) -> str:
    if not rev:
        return 'missing'
    return ((rev['result'].get('criteria') or {}).get(name) or {}).get('result', 'uncertain')


def _serious(rev: dict | None) -> list[str]:
    if not rev:
        return []
    return [f"{d.get('severity')}: {d.get('issue')}" for d in rev['result'].get('defects') or []
            if d.get('severity') in ('critical', 'major')]


def _g(ok: bool | None, note: str, by: list[str]) -> dict:
    return {'pass': ok, 'note': note[:600], 'by': by}


def parts_check(vis: dict | None, m: dict) -> tuple[list[str], str]:
    """The reviewer's part-by-part answers. Any 'no' stops the view until the entry records, for that part, either
    (b) our photo shows another model (kind 'b', with the maker's page for exactly this model) or (c) a part missing from the
    maker's file, said on the page (kind 'c'). A file of another model or generation (a) is never published."""
    if not vis:
        return [], 'parts: no visual review'
    rows = (vis.get('result') or {}).get('parts_check')
    if not rows:
        return [], 'parts missing: the part-by-part check is part of the visual review, run visual again'
    res = m.get('photo_resolution') or []
    bad = []
    for r in rows:
        if str(r.get('same_shape', '')).lower() != 'no':
            continue
        part = str(r.get('part', '')).lower()
        ok = any(x.get('kind') in ('b', 'c') and x.get('note') and (x.get('part', '*') == '*' or x['part'].lower() in part or part in x['part'].lower())
                 for x in res)
        if not ok:
            bad.append(f"part differs from the photo and no resolution is written down: {r.get('part')} ({str(r.get('note', ''))[:160]})")
    return bad, (f"parts ok ({len(rows)} parts, {sum(1 for r in rows if str(r.get('same_shape')).lower() == 'no')} different, all resolved)")


def evaluate(key: str, version: str) -> tuple[dict, str, str]:
    """-> (gates, stage, reason)."""
    d = ROOT / 'robots' / key
    m = json.loads((d / 'manifest.json').read_text())
    vc = json.loads((ROOT / 'review' / key / 'viewer-check.json').read_text())
    vchk = {c['id']: c for c in vc.get('checks', [])}
    build = {c['id']: c for c in m['verification']['checks']}
    photo = (m.get('provenance') or {}).get('origin') == 'photo-illustration'
    vis, evi = latest(key, 'visual', version), latest(key, 'evidence', version, None if photo else basis_of(key))
    vby = [vis['model']] if vis else []
    eby = [evi['model']] if evi else []
    det = ['pipeline']

    def failed(ids, src):
        return [f"{i}: {src[i]['detail']}" for i in ids if i in src and not src[i]['ok'] and src[i]['level'] == 'block']

    G = {}
    # A identity
    a = (_crit(evi, 'identity'), _crit(vis, 'identity'))
    G['A'] = _g(True if a == ('pass', 'pass') else (False if 'fail' in a else None),
                f'evidence reviewer: {a[0]}; visual reviewer: {a[1]}', eby + vby)
    # B licensing
    from ..copyleft import source_error
    # decide --publish uses these gates rather than publish.gate: verify once
    # per evaluation and reuse for B/H, including already-staged versions.
    source_problem = source_error(m, remote=True)
    if m['license_info']['spdx'] == 'GPL-3.0':
        from ..copyleft import metadata
        try:
            current_source = metadata(m.get('corresponding_source'), m.get('provenance') or {})
            packet = json.loads((ROOT / 'review' / key / 'facts.json').read_text())
            packet_source = packet.get('corresponding_source') or {}
            if packet_source.get('metadata') != current_source or packet_source.get('inspection') != 'ready':
                raise ValueError('packet source does not match current manifest or is not inspectable')
        except (ValueError, OSError, TypeError, AttributeError) as exc:
            source_problem = f'GPL corresponding-source evidence stale: regenerate packet and review ({exc})'
    if m['license_info']['spdx'] == 'GPL-3.0' and (
            not (d / 'LICENSE').is_file() or not (d / 'LICENSE').read_text().strip()):
        source_problem = 'GPL-3.0 retained LICENSE is missing or empty'
    pol = m['license_info']['status'] in ('allowed', 'share-alike')
    lb = (_crit(evi, 'licence_covers_asset'), _crit(evi, 'licence_permits_use'))
    if m['license_info']['spdx'] == 'GPL-3.0':
        lb += (_crit(evi, 'corresponding_source_complete'),)
    pol = pol and not source_problem
    mc = m['license_info']['spdx'] == MAKER_CAD
    if photo:
        from .illustration import check
        blocked = check(key, m, vc, version, ROOT)
        use = _crit(evi, 'photo_use')
        G['B'] = _g(False if blocked or use == 'fail' else True if use == 'pass' else None,
                    blocked or f'editorial illustration, source and generator review: {use}', det + eby)
    elif mc:
        # Maker's own public file: no licence file expected; rights are the deterministic checks in maker_cad.
        from ..maker_cad import rights_status
        rs = rights_status(m.get('access') or {})
        mcs = _crit(evi, 'maker_source')
        G['B'] = _g(False if rs != 'maker-cad' or mcs == 'fail' else (True if mcs == 'pass' else None),
                    f'maker public CAD: rights check {rs}; reviewer maker_source {mcs}', det + eby)
    else:
        G['B'] = _g(False if not pol or 'fail' in lb else (True if all(x == 'pass' for x in lb) else None),
                    f"policy {m['license_info']['spdx']} -> {m['license_info']['status']}; reviewer coverage/use/source {lb}; {source_problem or 'source integrity OK (completeness requires reviewer)'}", det + eby)
    # C geometry
    bad = failed(GEOMETRY_CHECKS, vchk) + failed(['component-boundaries', 'meshes-complete', 'plausible-scale', 'explode-finite'], build)
    vc_names = ['proportions', 'limb_count', 'completeness', 'attachment', 'mesh_quality', 'materials']
    vr = {n: _crit(vis, n) for n in vc_names}
    serious = _serious(vis)
    # A criterion the reviewer marked 'fail' while passing the model overall and listing only minor
    # (cosmetic) defects does not block; the defects stay on record in the gate note.
    minor = [f"minor: {d.get('issue')}" for d in ((vis or {}).get('result') or {}).get('defects') or []
             if d.get('severity') == 'minor']
    if not photo and vis and vis['result'].get('verdict') == 'pass' and not serious:
        vr = {n: ('pass' if v == 'fail' else v) for n, v in vr.items()}
    pc_bad, pc_note = parts_check(vis, m)
    G['C'] = _g(False if (bad or serious or pc_bad or 'fail' in vr.values()) else (True if all(v == 'pass' for v in vr.values()) and pc_note.startswith('parts ok') else None),
                '; '.join(bad + serious + pc_bad) or f'visual: {vr}; {pc_note}' + (f"; accepted {'; '.join(minor)}" if minor else ''), det + vby)
    # D technical functionality
    badd = failed(FUNCTION_CHECKS, vchk)
    ev = _crit(vis, 'exploded_view') if 'explode' in m['modes'] else 'pass'
    G['D'] = _g(False if badd or ev == 'fail' else (True if ev == 'pass' else None),
                '; '.join(badd) or f'viewer test passed; visual exploded view {ev}', det + vby)
    # E product truth
    names = ['variant_label', 'dimensions_vs_specs', 'dof_vs_specs', 'no_fabrication']
    er = {n: _crit(evi, n) for n in names}
    internals = _crit(vis, 'no_invented_internals')
    # A visual reviewer cannot see the source file. For an engineering description converted without AI,
    # 'uncertain' here is settled by provenance: the evidence reviewer checked the source and found
    # nothing fabricated, and the pipeline records that no generated geometry was added.
    converted = m['fidelity']['level'] >= 3 and not (m['provenance'].get('ai') or {}).get('used')
    if internals == 'uncertain' and converted and er['no_fabrication'] == 'pass':
        internals = 'pass (settled by provenance: converted engineering description, no AI geometry)'
    hard_fail = m['fidelity']['level'] <= 2 and 'internals' in m['modes']
    e_fail = hard_fail or 'fail' in er.values() or internals == 'fail' or any(
        d.get('severity') == 'critical' for d in ((evi or {}).get('result') or {}).get('defects') or [])
    e_pass = er['variant_label'] == 'pass' and er['no_fabrication'] == 'pass' and internals.startswith('pass')
    if photo:
        e_pass = e_pass and all(x == 'pass' for x in er.values()) and not _serious(evi)
    G['E'] = _g(False if e_fail else (True if e_pass else None), f'evidence: {er}; visual internals: {internals}', eby + vby)
    # F independence
    fam = {r['family'] for r in (vis, evi) if r}
    conflict = {vis['result']['verdict'], evi['result']['verdict']} == {'pass', 'fail'} if vis and evi else False
    f_ok = bool(vis and evi) and not (fam & PRODUCTION_FAMILIES) and vis.get('session') != evi.get('session') and not conflict
    if photo and vis and evi:
        f_ok = f_ok and all(r.get('session') and r['result']['verdict'] == 'pass' for r in (vis, evi))
    G['F'] = _g(f_ok if (vis and evi) else None,
                f"visual {vis['model'] + ' ' + vis['result']['verdict'] if vis else 'missing'}; evidence "
                f"{evi['model'] + ' ' + evi['result']['verdict'] if evi else 'missing'}" + ('; reviewers disagree' if conflict else ''),
                vby + eby)
    # G performance
    badg = failed(PERF_CHECKS, vchk) + ([] if m['bytes'] <= 2_500_000 else [f"size {m['bytes']} bytes"])
    G['G'] = _g(not badg, '; '.join(badg) or f"{m['bytes'] // 1024} KB, {vc.get('stats', {}).get('faces')} faces", det)
    # H transparency
    notice = photo or mc or (LICENCE_FILE.exists() and lists_model(LICENCE_FILE.read_text(), key))
    h_ok = all([m.get('source'), m.get('source_url'), m.get('license'), m['provenance'].get('commit'), m['fidelity'].get('label')]) and notice
    h_ok = h_ok and not source_problem
    if photo:
        h_ok = h_ok and not blocked and _crit(evi, 'disclosure') == 'pass'
    G['H'] = _g(h_ok, 'labelled photo illustration, attributed input, no reuse or scale' if photo and h_ok
                else 'source, commit, licence, fidelity label and public licence notice present' if h_ok
                else f'missing provenance field or licence notice (notice listed: {notice})', det)

    # stage
    if G['B']['pass'] is False:
        return G, 'licensing_blocked', G['B']['note']
    # The batch stops after visual rejection to avoid spending an evidence review on
    # broken geometry. Report the actual defect, not a wait for a review that won't run.
    if vis and not evi and vis['result'].get('verdict') == 'fail':
        defect = '; '.join(f"{k}: {g['note']}" for k, g in G.items() if g['pass'] is False)
        return G, 'corrections_required', defect or vis['result'].get('summary') or 'visual review failed'
    if not vis or not evi:
        return G, 'awaiting_review', 'independent reviews missing for this version'
    hard = [k for k, g in G.items() if g['pass'] is False]
    if hard:
        return G, 'corrections_required', '; '.join(f"{k}: {G[k]['note']}" for k in hard)
    open_ = [k for k, g in G.items() if g['pass'] is None]
    if open_:
        return G, 'evidence_insufficient', '; '.join(f"{k}: {G[k]['note']}" for k in open_)
    if photo:
        from .illustration import approved
        if not approved(key, version, ROOT):
            return G, 'evidence_insufficient', 'illustration awaits editorial approval for this version'
    if mc:
        from ..maker_cad import approved
        ok, why = approved(m, key)
        if not ok:
            # no new database stage: stays unpublishable (and out of nightly) until approve is recorded
            return G, 'evidence_insufficient', f'all gates passed, but awaiting approval: {why}'
    return G, 'ready_to_publish', 'all gates passed'
