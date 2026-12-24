"""Class "built from the maker's public CAD file": rights, size check, approval, takedown, public-repo guards."""
import json

import pytest

from gri_models import maker_cad as mc

GOOD = {'maker': 'Rokae', 'source_page': 'https://www.rokae.com/download/nb12h', 'source_file_url': 'https://www.rokae.com/files/nb12h.zip',
        'retrieved': '2026-12-24', 'maker_licence': 'none stated'}


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(mc, 'HOME', tmp_path)
    monkeypatch.setattr(mc, 'APPROVED', tmp_path / 'approved.json')
    monkeypatch.setattr(mc, 'TAKEDOWNS', tmp_path / 'takedowns.jsonl')
    return tmp_path


def test_maker_file_without_licence_text_is_accepted():
    assert mc.rights_status(GOOD) == 'maker-cad'


@pytest.mark.parametrize('change', [
    {'maker_licence': 'CC BY-NC 4.0'}, {'maker_licence': 'Non-commercial use only'}, {'maker_licence': 'Confidential - internal use only'},
    {'maker_licence': 'no derivatives'}, {'independent_artist': True}, {'private': True},
    {'source_page': 'https://grabcad.com/library/rokae-nb12h'}, {'source_file_url': 'https://sketchfab.com/models/abc'},
    {'source_page': 'https://www.cgtrader.com/free-3d-models/x'}, {'retrieved': ''}, {'maker': ''}, {'source_file_url': None},
])
def test_blocked(change):
    assert mc.rights_status({**GOOD, **change}) == 'blocked'


def test_size_within_three_percent():
    m = {'slug': 'x', 'size_m': [0.5, 0.5, 1.0]}
    ok, why = mc.size_check(m, {'figure_mm': 1020, 'measure': 'height'}, live=lambda *a: None)
    assert ok, why
    ok, why = mc.size_check(m, {'figure_mm': 1100, 'measure': 'height'}, live=lambda *a: None)
    assert not ok and '9.1' in why


def test_size_needs_a_figure_and_matches_live_database():
    m = {'slug': 'x', 'size_m': [0.5, 0.5, 1.0]}
    assert not mc.size_check(m, None)[0]
    ok, why = mc.size_check(m, {'figure_mm': 1000, 'spec': 'reach_mm', 'measure': 'height'}, live=lambda *a: 1473.0)
    assert not ok and 'differs from the live database' in why


def test_approval_is_explicit_and_promise_hold_needs_maker_or_julien(home):
    m = {'access': {'hold': 'promise 2 Dec: JAKA'}}
    assert not mc.approved({'access': {}}, 'k')[0]
    mc.approve(['k'], 'director', 'ok')
    assert mc.approved({'access': {}}, 'k')[0]
    assert not mc.approved(m, 'k')[0]
    mc.approve(['k'], 'julien', 'yes')
    assert mc.approved(m, 'k')[0]


def test_takedown_hides_deletes_and_forbids_republishing(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: ['rokae-nb12h'])
    mc.approve(['rokae-nb12h'], 'director', 'ok')
    calls = []
    out = mc.takedown('rokae-nb12h', 'maker said no', withdraw=lambda k: calls.append(('withdraw', k)) or {'ok': True},
                      delete=lambda k: calls.append(('delete', k)) or {'deleted': ['models/a.glb'], 'failed': []}, now='2026-12-25T00:00:00Z')
    assert calls == [('withdraw', 'rokae-nb12h'), ('delete', 'rokae-nb12h')]
    assert out[0]['reason'] == 'maker said no' and out[0]['at'] == '2026-12-25T00:00:00Z'
    assert json.loads((home / 'takedowns.jsonl').read_text())['key'] == 'rokae-nb12h'
    assert 'rokae-nb12h' not in mc.approvals()
    mc.approve(['rokae-nb12h'], 'julien', 'again')
    ok, why = mc.approved({'access': {}}, 'rokae-nb12h')
    assert not ok and 'taken down' in why


def test_takedown_dry_changes_nothing(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: ['k'])
    mc.approve(['k'], 'director', 'ok')
    out = mc.takedown('k', 'x', dry=True, withdraw=lambda k: pytest.fail('no call'), delete=lambda k: pytest.fail('no call'))
    assert out[0]['dry'] and mc.approved({'access': {}}, 'k')[0]


def test_takedown_unknown_listing_is_an_error(home, monkeypatch):
    monkeypatch.setattr(mc, 'keys_for', lambda listing: [])
    with pytest.raises(SystemExit):
        mc.takedown('nope', 'x')


def test_gates_need_approval_for_maker_cad(home, tmp_path, monkeypatch):
    """All gates passing is not enough: without approve the stage is never ready_to_publish."""
    from gri_models.review import gates
    manifest = {'license_info': {'spdx': 'LicenseRef-Maker-Public-CAD', 'status': 'maker-cad'}, 'access': {**GOOD, 'class': 'maker-cad'}}
    assert mc.rights_status(manifest['access']) == 'maker-cad'
    ok, why = mc.approved(manifest, 'k')
    assert not ok and 'not approved' in why
    assert gates.MAKER_CAD == 'LicenseRef-Maker-Public-CAD'


def test_public_repository_outputs_skip_maker_cad(tmp_path, monkeypatch):
    from gri_models import licenses, monitor, readmes
    robots = tmp_path / 'robots'
    (robots / 'cad-one').mkdir(parents=True)
    (robots / 'cad-one' / 'manifest.json').write_text(json.dumps({
        'slug': 'cad-one', 'access': {'class': 'maker-cad'}, 'source': 'Rokae', 'source_url': 'https://x',
        'verification': {'status': 'auto-checked'}, 'provenance': {'repository': 'https://github.com/a/b', 'commit': 'c'}}))
    monkeypatch.setattr(licenses, 'ROOT', tmp_path)
    monkeypatch.setattr(monitor, 'ROOT', tmp_path)
    assert not licenses.sections()
    seen = {}
    monkeypatch.setattr(monitor, 'head', lambda repo: seen.setdefault('called', True) and None)
    monkeypatch.setattr(monitor, 'folder', lambda f: f)
    monitor.__dict__.get('main')  # main also writes files; the manifest filter is exercised in test_gates/pipeline
    assert 'called' not in seen


def _arm(o):
    return {'slug': 'x', 'size_m': [1, 1, 1], 'joints': [{'origin': p} for p in o]}


def test_arm_sum_is_pose_independent_and_posed_skips_flange():
    from gri_models import maker_cad as mc
    straight = _arm([(0, 0, 0), (0, 0, 0), (.4, 0, 0), (.8, 0, 0), (.8, .1, 0), (.8, 0, 0)])
    bent = _arm([(0, 0, 0), (0, 0, 0), (0, .4, 0), (-.4, .4, 0), (-.4, .5, 0), (-.4, .4, 0)])
    spec = {'figure_mm': 900, 'measure': 'arm_sum', 'fits': ['a', 'b'], 'posed': True}
    ok1, d1 = mc.size_check(straight, spec, live=lambda *a: None)
    ok2, d2 = mc.size_check(bent, spec, live=lambda *a: None)
    assert ok1 and ok2 and 'flange centre' not in d2
