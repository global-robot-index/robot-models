"""Publication gates A-H on fixture packages (offline). Run: .venv/bin/python -m pytest -q"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from gri_models.review import gates, reviewers

KEY = 'acme-arm-1'
V = 'abc123def456'
VISUAL = ['identity', 'proportions', 'limb_count', 'completeness', 'attachment', 'mesh_quality', 'materials',
          'parts_labels', 'exploded_view', 'no_invented_internals']
EVIDENCE = ['identity', 'variant_label', 'licence_covers_asset', 'licence_permits_use', 'dimensions_vs_specs',
            'dof_vs_specs', 'no_fabrication']
CHECKS = sorted(gates.GEOMETRY_CHECKS | gates.FUNCTION_CHECKS | gates.PERF_CHECKS)


def review(role, verdict='pass', family='openai', session='s1', version=V, **crit):
    names = VISUAL if role == 'visual' else EVIDENCE
    criteria = {n: {'result': crit.get(n, 'pass'), 'note': ''} for n in names}
    result = {'verdict': verdict, 'criteria': criteria, 'defects': [], 'summary': ''}
    if role == 'visual':
        result['parts_check'] = crit.get('parts_check', [{'part': 'base', 'same_shape': 'yes', 'note': ''}])
    return {'role': role, 'protocol': reviewers.PROTOCOL, 'version': version, 'model': f'{family}/m', 'family': family,
            'session': session, 'result': result}


MANIFEST = {
    'modes': ['orbit', 'explode', 'parts', 'joints'], 'bytes': 800_000,
    'fidelity': {'level': 3, 'label': 'Engineering description'},
    'license_info': {'spdx': 'BSD-3-Clause', 'status': 'allowed'},
    'source': 'acme/arm', 'source_url': 'https://example.org/acme/arm', 'license': 'BSD-3-Clause',
    'provenance': {'commit': 'deadbeef', 'ai': {'used': False}},
    'verification': {'checks': [{'id': i, 'ok': True, 'level': 'block', 'detail': ''} for i in
                                ('component-boundaries', 'meshes-complete', 'plausible-scale', 'explode-finite')]},
}


@pytest.fixture
def pkg(tmp_path, monkeypatch):
    monkeypatch.setattr(gates, 'ROOT', tmp_path)
    notice = tmp_path / 'notice.txt'
    notice.write_text(f'Used for: {KEY}\n')
    monkeypatch.setattr(gates, 'LICENCE_FILE', notice)

    def make(manifest=None, visual=..., evidence=..., checks_failed=(), extra=()):
        (tmp_path / 'robots' / KEY).mkdir(parents=True, exist_ok=True)
        (tmp_path / 'robots' / KEY / 'manifest.json').write_text(json.dumps(manifest or MANIFEST))
        rd = tmp_path / 'review' / KEY / 'reviews'
        rd.mkdir(parents=True, exist_ok=True)
        checks = [{'id': i, 'ok': i not in checks_failed, 'level': 'block', 'detail': 'x'} for i in CHECKS]
        (tmp_path / 'review' / KEY / 'viewer-check.json').write_text(json.dumps({'checks': checks, 'stats': {'faces': 1000}}))
        recs = [('visual', review('visual', session='v1') if visual is ... else visual),
                ('evidence', review('evidence', family='qwen', session='e1') if evidence is ... else evidence), *extra]
        n = {}
        for role, r in recs:
            if r is None:
                continue
            n[role] = n.get(role, 0) + 1
            (rd / f'{role}-{n[role]}.json').write_text(json.dumps(r))
        return gates.evaluate(KEY, V)
    return make


def test_all_gates_pass(pkg):
    G, stage, _ = pkg()
    assert stage == 'ready_to_publish'
    assert all(G[k]['pass'] is True for k in 'ABCDEFGH')


def test_evidence_pass_does_not_clear_major_reference_mismatch(pkg):
    evidence = review('evidence', session='e1')
    evidence['result']['defects'] = [{'severity': 'major', 'issue': 'Reference shows another model'}]
    checks, stage, reason = pkg(evidence=evidence)
    assert stage == 'corrections_required'
    assert checks['E']['pass'] is False
    assert 'Reference shows another model' in reason


def test_photo_requires_reviewed_exterior_and_matching_approval(pkg, tmp_path):
    from gri_models.review import illustration as ill

    pkg()
    out = tmp_path / 'review' / KEY
    model = tmp_path / 'robots' / KEY / 'model.glb'
    model.write_bytes(b'glb')
    m = copy.deepcopy(MANIFEST)
    p = dict(page=m['source_url'], slug=KEY, eligible=True, maker='Acme', photo='photo.png', model=ill.sha(model))
    for f in ['sheet.png', 'reference.png', 'preview-still.png']:
        (out / f).write_bytes(f.encode())
        p[f] = ill.sha(out / f)
    p['viewer-check.json'] = ill.sha(out / 'viewer-check.json')
    m.update(license_info={'spdx': None, 'status': 'editorial-view-only'}, license='View only',
             photo_source=p, credit='Acme', bytes=3, modes=['orbit'], joints=[], bodies=[{}], parts=[{'fields': []}],
             fidelity={'level': 1, 'label': 'Illustrative exterior'}, limitations=[ill.NOTICE])
    m['provenance'].update(origin=ill.ORIGIN, ai=dict(used=True, tool='TripoSR', version=ill.TOOLS['TripoSR'],
                                                     inputs=[p['page']]))
    m['verification']['status'] = 'auto-checked'
    (out / 'facts.json').write_text(json.dumps(dict(model_version=V, manifest=m)))
    e = review('evidence', session='e1')
    assert pkg(manifest=m, evidence=e)[1] != 'ready_to_publish'
    e['result']['criteria'].update(photo_use={'result': 'pass'}, disclosure={'result': 'pass'})
    assert pkg(manifest=m, evidence=e)[1] == 'evidence_insufficient'
    path = out / '.editorial-approval.json'
    for version in ['stale', V]:
        path.write_text(json.dumps(dict(key=KEY, version=version, reviewer='ed', reason='checked', at='today')))
        assert (pkg(manifest=m, evidence=e)[1] == 'ready_to_publish') == (version == V)
    assert pkg(manifest=m, evidence=e, visual=review('visual', session='e1'))[1] != 'ready_to_publish'
    assert pkg(manifest=m, evidence=e, visual=review('visual', materials='fail'))[1] != 'ready_to_publish'
    assert pkg(manifest=dict(m, joints=[{'name': 'fake'}]), evidence=e)[1] != 'ready_to_publish'
    (out / 'sheet.png').write_bytes(b'changed')
    assert pkg(manifest=m, evidence=e)[1] != 'ready_to_publish'


def test_licence_policy_blocks_even_with_passing_reviews(pkg):
    m = copy.deepcopy(MANIFEST)
    m['license_info'] = {'spdx': None, 'status': 'review'}
    G, stage, _ = pkg(manifest=m)
    assert stage == 'licensing_blocked' and G['B']['pass'] is False


def test_missing_review_waits(pkg):
    _, stage, _ = pkg(evidence=None)
    assert stage == 'awaiting_review'


def test_batch_stopped_after_visual_failure_needs_a_fix_not_a_reviewer(pkg):
    visual = review('visual', verdict='fail', attachment='fail')
    visual['result']['defects'] = [{'severity': 'major', 'issue': 'Floating wrist'}]
    G, stage, reason = pkg(visual=visual, evidence=None)
    assert stage == 'corrections_required' and 'Floating wrist' in reason
    assert G['F']['pass'] is None


def test_review_of_another_version_does_not_count(pkg):
    _, stage, _ = pkg(evidence=review('evidence', family='qwen', session='e1', version='000000000000'))
    assert stage == 'awaiting_review'


def test_invalid_and_old_protocol_reviews_are_ignored(pkg):
    bad = review('evidence', family='qwen', session='e1')
    bad['invalid'] = 'left the sandbox: read /etc/passwd'
    old = review('evidence', family='qwen', session='e2')
    old['protocol'] = reviewers.PROTOCOL - 1
    _, stage, _ = pkg(evidence=bad, extra=[('evidence', old)])
    assert stage == 'awaiting_review'


def test_reviewers_disagree_means_corrections(pkg):
    G, stage, _ = pkg(evidence=review('evidence', verdict='fail', family='qwen', session='e1', dimensions_vs_specs='fail'))
    assert stage == 'corrections_required'
    assert G['F']['pass'] is False and 'disagree' in G['F']['note']
    assert G['E']['pass'] is False


def test_production_model_family_cannot_review(pkg):
    G, stage, _ = pkg(visual=review('visual', family='anthropic', session='v1'))
    assert G['F']['pass'] is False and stage == 'corrections_required'


def test_same_session_is_not_independent(pkg):
    G, _, _ = pkg(visual=review('visual', session='same'), evidence=review('evidence', family='qwen', session='same'))
    assert G['F']['pass'] is False


def test_uncertain_identity_is_insufficient_evidence(pkg):
    G, stage, _ = pkg(visual=review('visual', verdict='uncertain', session='v1', identity='uncertain'))
    assert G['A']['pass'] is None and stage == 'evidence_insufficient'


def test_minor_cosmetic_defect_is_accepted_but_recorded(pkg):
    v = review('visual', session='v1', materials='fail')
    v['result']['defects'] = [{'severity': 'minor', 'issue': 'striped joint band', 'where': 'J4', 'fix_hint': ''}]
    G, stage, _ = pkg(visual=v)
    assert G['C']['pass'] is True and 'striped joint band' in G['C']['note']
    assert stage == 'ready_to_publish'


def test_major_defect_blocks_geometry(pkg):
    v = review('visual', session='v1')
    v['result']['defects'] = [{'severity': 'major', 'issue': 'forearm labelled wrist', 'where': '', 'fix_hint': ''}]
    G, stage, _ = pkg(visual=v)
    assert G['C']['pass'] is False and stage == 'corrections_required'


def test_failed_viewer_check_blocks(pkg):
    G, stage, _ = pkg(checks_failed=('explode-reversible',))
    assert G['D']['pass'] is False and stage == 'corrections_required'


def test_internals_uncertain_settled_only_for_converted_engineering_models(pkg):
    v = review('visual', session='v1', no_invented_internals='uncertain')
    G, _, _ = pkg(visual=v)
    assert G['E']['pass'] is True
    m = copy.deepcopy(MANIFEST)
    m['fidelity'] = {'level': 2, 'label': 'Segmented exterior'}
    m['provenance']['ai'] = {'used': True}
    G, stage, _ = pkg(manifest=m, visual=v)
    assert G['E']['pass'] is None and stage == 'evidence_insufficient'


def test_internals_mode_below_fidelity_3_fails(pkg):
    m = copy.deepcopy(MANIFEST)
    m['fidelity'] = {'level': 2, 'label': 'Segmented exterior'}
    m['modes'] = [*m['modes'], 'internals']
    G, stage, _ = pkg(manifest=m)
    assert G['E']['pass'] is False and stage == 'corrections_required'


def test_missing_licence_notice_blocks_transparency(pkg, tmp_path):
    G0, _, _ = pkg()
    (tmp_path / 'notice.txt').write_text('Used for: someone-else\n')
    G, stage, _ = gates.evaluate(KEY, V)
    assert G0['H']['pass'] is True and G['H']['pass'] is False and stage == 'corrections_required'


def test_sibling_and_repository_name_do_not_credit_the_original_model(pkg, tmp_path):
    pkg()
    path = tmp_path / 'notice.txt'
    path.write_text(f'maker/{KEY} (https://github.com/maker/{KEY})\nUsed for: {KEY}-v2\n')
    assert gates.evaluate(KEY, V)[0]['H']['pass'] is False
    path.write_text(f'Used for: {KEY}-v2, {KEY}, another-robot\n')
    assert gates.evaluate(KEY, V)[0]['H']['pass'] is True


def test_oversized_model_fails_performance(pkg):
    m = copy.deepcopy(MANIFEST)
    m['bytes'] = 3_000_000
    G, _, _ = pkg(manifest=m)
    assert G['G']['pass'] is False


def test_evidence_review_carries_over_only_while_evidence_is_unchanged(pkg, tmp_path):
    from gri_models.review.evidence import evidence_basis
    facts = {'gri_listing': {'slug': KEY}, 'gri_specs': [{'key': 'payload_kg', 'value': 5}],
             'technical_checks': {'stats': {'faces': 1}}, 'model_version': V}
    (tmp_path / 'review' / KEY).mkdir(parents=True, exist_ok=True)
    (tmp_path / 'review' / KEY / 'facts.json').write_text(json.dumps(facts))
    old = review('evidence', family='qwen', session='e1', version='0ld0ld0ld0ld')
    old['evidence_basis'] = evidence_basis({**facts, 'technical_checks': {'stats': {'faces': 2}}, 'model_version': 'x'})
    _, stage, _ = pkg(evidence=old)
    assert stage == 'ready_to_publish'  # only file statistics changed: the evidence still holds
    facts['gri_specs'][0]['value'] = 3
    (tmp_path / 'review' / KEY / 'facts.json').write_text(json.dumps(facts))
    _, stage, _ = pkg(evidence=old)
    assert stage == 'awaiting_review'  # listing data changed: evidence must be reviewed again


def test_visual_review_never_carries_over_to_a_new_file(pkg):
    _, stage, _ = pkg(visual=review('visual', session='v1', version='0ld0ld0ld0ld'))
    assert stage == 'awaiting_review'


def test_part_by_part_no_needs_written_resolution(pkg):
    bad = [{'part': 'base', 'same_shape': 'no', 'note': 'cone, photo shows cylinder'}]
    G, stage, why = pkg(visual=review('visual', session='v1', parts_check=bad))
    assert not G['C']['pass'] and 'base' in G['C']['note']
    m = dict(MANIFEST, photo_resolution=[{'part': 'base', 'kind': 'b', 'note': 'listing photo is of the C variant', 'page': 'https://x'}])
    G, stage, _ = pkg(manifest=m, visual=review('visual', session='v1', parts_check=bad))
    assert G['C']['pass']
    G, stage, _ = pkg(visual=review('visual', session='v1', parts_check=[]))
    assert not G['C']['pass'] and G['C']['pass'] is not True
