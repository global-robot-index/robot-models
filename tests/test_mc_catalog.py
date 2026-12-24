"""Offline tests for ops/mc_catalog.py: which source-file rows become maker-CAD catalog entries, the size-check
measure by category, and the six-axis-arm definition proof. Fake inventory rows, fake database, tiny files."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ops'))
import mc_catalog as mc  # noqa: E402

HEAD = ['listing', 'has_3d_today', 'status', 'matched_by', 'file', 'MB', 'source', 'page', 'licence', 'origin']


def row(slug, file, **kw):
    r = dict(zip(HEAD, [slug, 'False', 'ready', 'file', file, '1', f'https://maker.example/dl/{slug}', 'https://maker.example/page', 'none stated', 'maker']))
    r.update(kw)
    return r


def robot(slug, cat, status='published', company='c1'):
    return {'id': 'id-' + slug, 'slug': slug, 'name_en': slug.upper(), 'category_slug': cat, 'status': status, 'company_id': company}


def make_db(robots, specs=None, companies=None):
    return mc.Db({r['slug']: r for r in robots}, companies or {'c1': {'name_en': 'Acme Robotics Co', 'short_name': 'Acme'}, 'c2': {'name_en': 'Other', 'short_name': 'Other'}},
                 {('id-' + s, f): v for (s, f), v in (specs or {}).items()})


@pytest.fixture
def src(tmp_path):
    (tmp_path / 'files').mkdir()
    return tmp_path


def step(src, name):
    (src / 'files' / name).write_text('ISO-10303-21;')
    return f'files/{name}'


def run(rows, db, src, **kw):
    return mc.convert(rows, db, src, **kw)


def reasons(res):
    return {(s[0], s[2]) for s in res['skipped']}


# ---- skip rules ---------------------------------------------------------------------------------

def test_exact_model_with_figure_becomes_entry(src):
    db = make_db([robot('acme-m1', 'actuator')], {('acme-m1', 'diameter_mm'): 60})
    res = run([row('acme-m1', step(src, 'm1.step'))], db, src)
    e = res['entries'][0]
    assert e['gri'] == 'acme-m1' and e['access'] == 'maker-cad' and e['maker'] == 'Acme' and e['cat'] == 'actuator'
    assert e['src'] == f'file:{src}/files/m1.step' and e['source_page'] == 'https://maker.example/page'
    assert e['source_file_url'] == 'https://maker.example/dl/acme-m1' and e['maker_licence'] == 'none stated'
    assert e['opts']['size_check'] == {'figure_mm': 60.0, 'spec': 'diameter_mm', 'measure': 'diameter', 'how': e['opts']['size_check']['how']}
    assert e['priority'] == 1


@pytest.mark.parametrize('kw,why', [
    ({'licence': 'Apache License; Apache-2.0; listing still private (GRI#10)'}, 'wait'),
    ({'licence': 'Apache License; held listing'}, 'wait'),
    ({'licence': 'CC BY-NC 4.0'}, 'rights'),
    ({'licence': 'Confidential - internal use only'}, 'rights'),
    ({'licence': 'no derivatives'}, 'rights'),
    ({'source': 'https://grabcad.com/library/x'}, 'artist-site'),
    ({'page': 'https://sketchfab.com/3d-models/x'}, 'artist-site'),
    ({'origin': 'shop aifitlab.com'}, 'shop'),
    ({'origin': 'fiveages-sim, from Acme files'}, 'not-maker'),
    ({'origin': "robot-descriptions, copy of the maker's own repository (Acme)"}, 'not-maker'),
    ({'file': 'files/x.rar'}, 'format'),
    ({'file': 'files/x.usd'}, 'format'),
    ({'file': 'files/folder'}, 'format'),
    ({'file': 'files/missing.step'}, 'file-missing'),
    ({'source': ''}, 'no-source-url'),
])
def test_skip_rules(src, kw, why):
    step(src, 'x.step')
    db = make_db([robot('acme-m1', 'actuator')], {('acme-m1', 'diameter_mm'): 60})
    r = row('acme-m1', **{'file': 'files/x.step', **kw})
    res = run([r], db, src)
    assert not res['entries'] and reasons(res) == {('acme-m1', why)}


def test_shop_file_is_skipped_even_with_a_figure_and_listed(src):
    db = make_db([robot('dm-j1', 'actuator')], {('dm-j1', 'diameter_mm'): 60})
    res = run([row('dm-j1', step(src, 'a.stp'), origin='shop torquemicro.com')], db, src)
    assert reasons(res) == {('dm-j1', 'shop')} and not res['no_figure']


def test_maker_own_origin_written_other_than_maker(src):
    db = make_db([robot('acme-m1', 'actuator')], {('acme-m1', 'diameter_mm'): 60})
    for origin in ('Acme', 'Acme Robotics', "RLmodel, the maker's STEP"):
        assert len(run([row('acme-m1', step(src, 'a.step'), origin=origin)], db, src)['entries']) == 1, origin
    assert not run([row('acme-m1', step(src, 'a.step'), origin='Husarion')], db, src)['entries']


def test_listing_must_be_published_and_in_the_database(src):
    db = make_db([robot('acme-a', 'actuator', status='review')], {('acme-a', 'diameter_mm'): 60})
    res = run([row('acme-a', step(src, 'a.step')), row('acme-gone', step(src, 'a.step'))], db, src)
    assert reasons(res) == {('acme-a', 'listing-not-published'), ('acme-gone', 'listing-missing')}


def test_only_ready_rows_without_3d_are_read():
    rows = [row('a', 'f', status='family'), row('b', 'f', status='hold-promise'), row('c', 'f', status='private'),
            row('d', 'f', has_3d_today='True'), row('e', 'f')]
    assert [r['listing'] for r in mc.ready_rows(rows)] == ['e']


def test_already_hand_written_slug_is_not_repeated(src):
    db = make_db([robot('acme-m1', 'actuator')], {('acme-m1', 'diameter_mm'): 60})
    assert reasons(run([row('acme-m1', step(src, 'a.step'))], db, src, have={'acme-m1'})) == {('acme-m1', 'already-in-catalog')}


def test_zip_needs_exactly_one_step_member(src):
    db = make_db([robot('acme-a', 'actuator'), robot('acme-b', 'actuator'), robot('acme-c', 'actuator')],
                 {(s, 'diameter_mm'): 60 for s in ('acme-a', 'acme-b', 'acme-c')})
    for name, members in (('one.zip', ['m/part.STEP', 'm/readme.pdf']), ('two.zip', ['a.step', 'b.stp']), ('none.zip', ['a.sldprt'])):
        with zipfile.ZipFile(src / 'files' / name, 'w') as z:
            for m in members:
                z.writestr(m, 'x')
    res = run([row('acme-a', 'files/one.zip'), row('acme-b', 'files/two.zip'), row('acme-c', 'files/none.zip')], db, src)
    assert [e['gri'] for e in res['entries']] == ['acme-a'] and res['entries'][0]['opts']['step'] == {'member': 'm/part.STEP'}
    assert reasons(res) == {('acme-b', 'ambiguous'), ('acme-c', 'format')}


def test_two_different_files_for_one_listing_are_ambiguous_identical_ones_are_not(src):
    db = make_db([robot('acme-a', 'actuator'), robot('acme-b', 'actuator')], {(s, 'diameter_mm'): 60 for s in ('acme-a', 'acme-b')})
    res = run([row('acme-a', step(src, '1.step')), row('acme-a', step(src, '2.step')), row('acme-b', step(src, '1.step')), row('acme-b', 'files/1.step')], db, src)
    assert [e['gri'] for e in res['entries']] == ['acme-b'] and {s[2] for s in res['skipped']} == {'ambiguous'}


def test_no_figure_goes_to_the_report_not_the_catalog(src):
    db = make_db([robot('acme-h', 'dexterous-hand'), robot('acme-r', 'humanoid')], {('acme-h', 'stroke_mm'): 20})
    res = run([row('acme-h', step(src, 'h.step')), row('acme-r', step(src, 'r.step'))], db, src)
    assert not res['entries']
    assert {(n[0], n[1]) for n in res['no_figure']} == {('acme-h', 'dexterous-hand'), ('acme-r', 'humanoid')}
    assert dict((n[0], n[3]) for n in res['no_figure'])['acme-r'] == 'height_cm'


# ---- measure by category ---------------------------------------------------------------------------

@pytest.mark.parametrize('cat,specs,want', [
    ('humanoid', {'height_cm': 175}, ('height_cm', 'height', 1750.0)),
    ('quadruped', {'height_cm': 40}, ('height_cm', 'height', 400.0)),
    ('industrial-arm', {'reach_mm': 1473}, ('reach_mm', 'arm_sum', 1473.0)),
    ('cobot', {'reach_mm': 850}, ('reach_mm', 'arm_sum', 850.0)),
    ('actuator', {'diameter_mm': 62}, ('diameter_mm', 'diameter', 62.0)),
    ('actuator', {'wheel_diameter_mm': 120}, ('wheel_diameter_mm', 'diameter', 120.0)),
    ('reducer', {'diameter_mm': 90}, ('diameter_mm', 'diameter', 90.0)),
    ('lidar', {'height_mm': 70}, ('height_mm', 'height', 70.0)),
    ('other-component', {'diameter_mm': 30, 'height_mm': 70}, ('diameter_mm', 'diameter', 30.0)),
])
def test_measure_table(cat, specs, want):
    db = make_db([robot('s', cat)], {('s', k): v for k, v in specs.items()})
    got = mc.pick_figure(cat, db.robot('s'), db)
    assert got[:2] + (got[2],) == want


@pytest.mark.parametrize('cat,specs', [
    ('actuator', {'stroke_mm': 100}), ('actuator', {'rated_speed_rpm': 3000}), ('humanoid', {'weight_kg': 50}),
    ('amr', {'max_speed_ms': 2}), ('lidar', {'range_m': 100}), ('wheel', {'wheel_diameter_mm': 100}),
    ('cobot', {'height_cm': 40}), ('humanoid', {'reach_mm': 700}),
])
def test_no_figure_for_a_spec_that_is_not_an_extent(cat, specs):
    db = make_db([robot('s', cat)], {('s', k): v for k, v in specs.items()})
    assert mc.pick_figure(cat, db.robot('s'), db) is None


def test_priority_order_reader_list_first_then_groups(src):
    cats = {'hand': 'dexterous-hand', 'motor': 'actuator', 'arm': 'industrial-arm', 'cobot': 'cobot', 'humanoid': 'humanoid', 'legs': 'quadruped', 'amr': 'mobile-manipulator'}
    robots = [robot(f'acme-{k}', c) for k, c in cats.items()]
    specs = {('acme-hand', 'diameter_mm'): 40, ('acme-motor', 'diameter_mm'): 60, ('acme-arm', 'reach_mm'): 900, ('acme-cobot', 'reach_mm'): 600,
             ('acme-humanoid', 'height_cm'): 170, ('acme-legs', 'height_cm'): 50, ('acme-amr', 'height_cm'): 120}
    rows = [row(r['slug'], step(src, r['slug'] + '.step')) for r in robots]
    res = run(rows, make_db(robots, specs), src, priority=['acme-motor'])
    assert [e['gri'] for e in res['entries']] == ['acme-motor', 'acme-humanoid', 'acme-legs', 'acme-cobot', 'acme-arm', 'acme-amr', 'acme-hand']
    assert [e['priority'] for e in res['entries']] == list(range(1, 8)) and res['entries'][0]['group'] == 'reader-priority'


# ---- six-axis arms -----------------------------------------------------------------------------

def arm_urdf(path, upper, fore, wrist):
    """Six revolute joints in a line: arm_sum = |j3-j2| + |j4-j3| + |j6-j5| = upper + fore + wrist (m)."""
    offs = [0.1, 0.1, upper, fore, 0.05, wrist]
    links = ''.join(f'<link name="l{i}"/>' for i in range(7))
    joints = ''.join(f'<joint name="j{i + 1}" type="revolute"><parent link="l{i}"/><child link="l{i + 1}"/><origin xyz="0 0 {o}"/><axis xyz="0 1 0"/>'
                     f'<limit lower="-3" upper="3" effort="1" velocity="1"/></joint>' for i, o in enumerate(offs))
    path.write_text(f'<robot name="r">{links}{joints}</robot>')


def test_arm_sum_from_urdf(tmp_path):
    arm_urdf(tmp_path / 'a.urdf', 0.4, 0.3, 0.1)
    mm, why = mc.arm_sum_mm(tmp_path / 'a.urdf', 'urdf')
    assert mm == pytest.approx(0.4 * 1000 + 0.3 * 1000 + 100) and not why   # j3-j2 is `upper`, j4-j3 `fore`, j6-j5 `wrist`


def test_arm_needs_two_models_of_the_maker_within_one_percent(src):
    # reaches 800 and 1000 shown by the definition (within 1 %); the third model is 5 % off
    for n, (u, f, w) in {'a': (0.4, 0.3, 0.1), 'b': (0.5, 0.4, 0.1), 'c': (0.5, 0.4, 0.1)}.items():
        arm_urdf(src / 'files' / f'{n}.urdf', u, f, w)
    robots = [robot('acme-a', 'industrial-arm'), robot('acme-b', 'industrial-arm'), robot('acme-c', 'industrial-arm')]
    db = make_db(robots, {('acme-a', 'reach_mm'): 800, ('acme-b', 'reach_mm'): 1004, ('acme-c', 'reach_mm'): 1050})
    res = run([row(r['slug'], f"files/{r['slug'][-1]}.urdf") for r in robots], db, src)
    got = {e['gri']: e for e in res['entries']}
    assert set(got) == {'acme-a', 'acme-b'}
    for e in got.values():
        sc = e['opts']['size_check']
        assert sc['measure'] == 'arm_sum' and sc['fits'] == ['acme-a', 'acme-b'] and sc['pivot'] == 1 and not e['auto']['tentative']
    assert [(u[0], u[3]) for u in res['arm_unproven']] == [('acme-c', '1000.0')]
    assert reasons(res) == {('acme-c', 'arm-unproven')}


def test_a_single_model_is_not_a_proof_and_makers_are_not_mixed(src):
    arm_urdf(src / 'files' / 'a.urdf', 0.4, 0.3, 0.1)
    arm_urdf(src / 'files' / 'b.urdf', 0.4, 0.3, 0.1)
    robots = [robot('acme-a', 'industrial-arm'), robot('other-b', 'industrial-arm', company='c2')]
    db = make_db(robots, {('acme-a', 'reach_mm'): 800, ('other-b', 'reach_mm'): 800})
    res = run([row('acme-a', 'files/a.urdf'), row('other-b', 'files/b.urdf', origin='Other')], db, src)
    assert not res['entries'] and len(res['arm_unproven']) == 2
    assert 'only one model of the maker' in res['arm_unproven'][0][5]


def test_step_arm_without_joints_uses_longest_side_and_is_flagged_tentative(src):
    db = make_db([robot('acme-a', 'cobot')], {('acme-a', 'reach_mm'): 900})
    e = run([row('acme-a', step(src, 'a.step'))], db, src)['entries'][0]
    assert e['opts']['size_check']['measure'] == 'max' and e['opts']['size_check']['spec'] == 'reach_mm' and e['auto']['tentative']
    assert 'fits' not in e['opts']['size_check']


def test_arm_with_fewer_than_six_moving_joints_is_unproven(src):
    (src / 'files' / 'a.urdf').write_text('<robot name="r"><link name="a"/><link name="b"/><joint name="j" type="revolute"><parent link="a"/><child link="b"/></joint></robot>')
    db = make_db([robot('acme-a', 'industrial-arm')], {('acme-a', 'reach_mm'): 800})
    res = run([row('acme-a', 'files/a.urdf')], db, src)
    assert not res['entries'] and '1 moving joints' in res['arm_unproven'][0][5]


def test_entries_pass_the_rights_check_and_size_check_shape(src):
    from gri_models import maker_cad
    db = make_db([robot('acme-m1', 'humanoid')], {('acme-m1', 'height_cm'): 170})
    e = run([row('acme-m1', step(src, 'm.step'))], db, src)['entries'][0]
    assert maker_cad.rights_status(e) == 'maker-cad'
    ok, why = maker_cad.size_check({'slug': 'acme-m1', 'size_m': [0.5, 0.3, 1.7]}, e['opts']['size_check'], live=lambda *a: 170.0)
    assert ok, why
    assert not maker_cad.size_check({'slug': 'acme-m1', 'size_m': [0.5, 0.3, 1.5]}, e['opts']['size_check'], live=lambda *a: 170.0)[0]


def test_step_arms_get_a_name_based_part_map_other_parts_do_not(src):
    import re
    db = make_db([robot('acme-a', 'cobot'), robot('acme-m', 'actuator')], {('acme-a', 'reach_mm'): 900, ('acme-m', 'diameter_mm'): 60})
    res = run([row('acme-a', step(src, 'a.step')), row('acme-m', step(src, 'm.step'))], db, src)
    arm = next(e for e in res['entries'] if e['gri'] == 'acme-a')['opts']['parts']
    part = lambda name: next(p for rx, p in arm.items() if re.search(rx, name, re.I))  # noqa: E731
    assert [part(n) for n in ('NB12H-BASE-A', 'NB12H-SHOUWAN-A', 'NB12H-DABI-A', 'SOLID')] == ['base', 'wrist', 'arm', 'arm']
    assert 'parts' not in next(e for e in res['entries'] if e['gri'] == 'acme-m')['opts']


# ---- ops/mc_batch.py -------------------------------------------------------------------------------

def test_batch_reads_build_and_review_lines():
    import mc_batch as mb
    ok = "k: 8 bodies, 0 joints, 220000 faces, 1090 KB, h=1.477 m, parts=['base'], licence=X(maker-cad), checks=auto-checked [] [19s]"
    bad = "k: 1 bodies, 0 joints, 33689 faces, 163 KB, h=0.05 m, parts=['body'], licence=X(maker-cad), checks=failed ['size-vs-maker'] [45s]"
    assert mb.parse_build(ok, 'k') == (True, 'ok')
    assert mb.parse_build(bad, 'k') == (False, "failed checks: 'size-vs-maker'")
    assert mb.parse_build('k: ERROR ValueError: no STEP', 'k') == (False, 'ValueError: no STEP')
    assert not mb.parse_build('Traceback ...', 'k')[0]
    assert mb.parse_review('k: fail 99s openai/gpt-6.1-terra tools=5 parts_labels=fail ', 'k') == 'fail parts_labels=fail'
    assert mb.parse_review('k: pass 78s m tools=6 ', 'k') == 'pass'


def test_batch_never_publishes_or_approves(tmp_path):
    import mc_batch as mb
    for cmd in (['python', '-m', 'gri_models.review.run', 'decide', '=k', '--publish'], ['python', '-m', 'gri_models.maker_cad', 'approve', 'k']):
        with pytest.raises(AssertionError):
            mb.run_step(cmd, tmp_path / 'log', 5)


def test_batch_next_skips_built_reviewed_and_approved_keys(tmp_path, monkeypatch):
    import json
    import mc_batch as mb
    from gri_models import maker_cad
    auto = tmp_path / 'catalog_auto.json'
    auto.write_text(json.dumps([{'gri': k} for k in ('a', 'b', 'c', 'd', 'e')]))
    monkeypatch.setattr(mb, 'HOME', tmp_path)
    monkeypatch.setattr(maker_cad, 'APPROVED', tmp_path / 'approved.json')
    monkeypatch.setattr(maker_cad, 'TAKEDOWNS', tmp_path / 'takedowns.jsonl')
    (tmp_path / 'batch-20261224.tsv').write_text('key\tx\nb\t1\n')
    maker_cad.approve(['c'], 'julien', 'x')
    assert mb.next_keys(2, auto) == ['a', 'd']


def test_files_without_joints_say_the_view_is_static(src):
    db = make_db([robot('acme-m', 'actuator'), robot('acme-h', 'humanoid')], {('acme-m', 'diameter_mm'): 60, ('acme-h', 'height_cm'): 170})
    (src / 'files' / 'h.urdf').write_text('<robot name="r"/>')
    res = run([row('acme-m', step(src, 'm.step')), row('acme-h', 'files/h.urdf')], db, src)
    by = {e['gri']: e for e in res['entries']}
    assert 'static assembly' in by['acme-m']['limits'][0]['en'] and by['acme-m']['limits'][0]['zh']
    assert 'limits' not in by['acme-h']
