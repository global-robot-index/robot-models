"""Offline tests for ops/outreach_daily.py (no network, no email, no GitHub, no HighLevel).
Run: .venv/bin/python -m pytest -q tests/test_outreach_daily.py"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ops'))
import outreach_daily as od  # noqa: E402

UTC = timezone.utc
NOW = datetime(2026, 12, 10, 9, 30, tzinfo=UTC)          # a Thursday
CFG = od.load_config(Path('/nonexistent'))


def ms(d: datetime) -> int:
    return int(d.timestamp() * 1000)


# --- fakes ---------------------------------------------------------------------------------------

class FakeHL(od.HL):
    """Routes the HighLevel paths the job uses. convs: list of dicts; messages: {conv_id: [..]}; emails: {id: {...}}."""

    def __init__(self, convs=None, messages=None, emails=None, bodies=None, fail=None):
        super().__init__(call=self._route)
        self.convs, self.msgs, self.emails, self.bodies = convs or [], messages or {}, emails or {}, bodies or {}
        self.fail, self.calls = fail, []

    def _route(self, method, path, body=None):
        self.calls.append((method, path))
        assert method == 'GET', 'the job only reads through this client'
        if self.fail:
            return self.fail, {'message': 'boom'}
        u = urllib.parse.urlsplit(path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == '/conversations/search':
            qq = (q.get('query') or [''])[0].lower()
            rows = [c for c in self.convs if not qq or qq in (c.get('email') or '').lower()]
            return 200, {'conversations': rows[:100]}
        m = re.fullmatch(r'/conversations/([^/]+)/messages', u.path)
        if m:
            return 200, {'messages': {'messages': self.msgs.get(m.group(1), [])}}
        m = re.fullmatch(r'/conversations/messages/email/(.+)', u.path)
        if m:
            return (200, {'emailMessage': self.emails[m.group(1)]}) if m.group(1) in self.emails else (404, {})
        m = re.fullmatch(r'/conversations/messages/(.+)', u.path)
        if m:
            return 200, {'message': {'body': self.bodies.get(m.group(1), '')}}
        return 404, {}


def conv(cid, email, last, direction='outbound', tags=('gri', 'gri-3d-permission'), body=''):
    return {'id': cid, 'email': email, 'lastMessageDate': ms(last), 'lastMessageDirection': direction, 'tags': list(tags),
            'lastMessageBody': body, 'lastChannelAccount': [{'value': od.SENDER}]}


def omsg(mid, at, eid=None):
    return {'id': mid, 'dateAdded': at.isoformat().replace('+00:00', 'Z'), 'direction': 'outbound', 'messageType': 'TYPE_EMAIL',
            'meta': {'email': {'messageIds': [eid or mid + 'e'], 'subject': 's'}}}


def out_email(eid, frm=None, status='delivered'):
    return {'id': eid, 'direction': 'outbound', 'from': f'"Julien Gadea" <{frm or od.SENDER}>', 'status': status}


def busy_hl(n, status='delivered', frm=None, hours=2):
    """HighLevel showing n outbound emails in the last `hours` hours (one conversation each)."""
    convs, msgs, emails = [], {}, {}
    for i in range(n):
        at = NOW - timedelta(hours=hours)
        convs.append(conv(f'c{i}', f'x{i}@other{i}.com', at, tags=('gri', 'gri-price-request')))
        msgs[f'c{i}'] = [omsg(f'm{i}', at, f'e{i}')]
        emails[f'e{i}'] = out_email(f'e{i}', frm=frm, status=status)
    return FakeHL(convs, msgs, emails)


# --- world builder for planning ---------------------------------------------------------------------

def world(n=30, with_contacts=True, pending=2, extra_listings=()):
    listings, sweep, companies, contacts = [], [], [], []
    for i in range(n):
        man = f'Maker{i:02d} Robotics'
        slug = f'maker{i:02d}'
        companies.append({'id': f'cid{i}', 'slug': slug, 'name_en': man, 'short_name': f'Maker{i:02d}', 'name_zh': None, 'website': f'https://www.{slug}.com',
                          'website_zh': None, 'status': 'published', 'country': 'US'})
        pend = []
        for j in range(pending + (n - i) // 10):   # earlier makers have more pending listings
            ls = {'slug': f'{slug}-r{j}', 'name': f'R{j}', 'manufacturer': man, 'category': 'cobot', 'status': 'source_audit_pending', 'source': None,
                  'blocker': None, 'outreach': None}
            listings.append(ls)
            pend.append({'slug': ls['slug'], 'name': ls['name'], 'category': 'cobot', 'excluded_hold': False})
        sweep.append({'manufacturer': man, 'pending_listings': pend})
        if with_contacts:
            contacts.append({'id': i, 'company_id': f'cid{i}', 'channel': 'email', 'address': f'sales@{slug}.com', 'source_url': f'https://www.{slug}.com/contact',
                             'do_not_contact': False})
    listings += list(extra_listings)
    reg = {'queue': {'listings': listings}, 'sweep': {'manufacturers': sweep}, 'permissions': [], 'out1203': [], 'drafts1208': {}}
    db = {'companies': companies, 'contacts': contacts, 'outreach': [], 'pilot': [], 'robots': []}
    return od.Facts(reg), db


def led(tmp_path):
    return od.Ledger(tmp_path / 'ledger.json')


def plan_with(tmp_path, facts, db, hl=None, cfg=None, now=NOW, ledger=None, fetch=None):
    return od.stage_plan(ledger or led(tmp_path), hl if hl is not None else FakeHL(), facts, db, cfg or CFG, now,
                         fetch or (lambda u: (404, '')), {}, tmp_path / 'outbox')


# =====================================================================================================
# B: caps, duplicates, provenance
# =====================================================================================================

def test_hard_cap_of_20_even_when_config_asks_for_more(tmp_path):
    (tmp_path / 'config.json').write_text(json.dumps({'new_per_day': 500, 'followups_per_day': 500, 'global_outbound_24h': 500}))
    cfg = od.load_config(tmp_path)
    assert cfg['new_per_day'] == 20 and cfg['followups_per_day'] <= od.HARD_FOLLOWUPS and cfg['global_outbound_24h'] == 40
    facts, db = world(35)
    plan = plan_with(tmp_path, facts, db, cfg=cfg)
    assert len(plan['new']) == 20
    assert len({p['address'] for p in plan['new']}) == 20
    # ranked by pending count: the maker with the most pending listings comes first
    assert plan['new'][0]['pending_count'] >= plan['new'][-1]['pending_count']


def test_config_can_only_be_stricter(tmp_path):
    (tmp_path / 'config.json').write_text(json.dumps({'new_per_day': 5, 'pause_min': 1, 'max_emails_per_maker': 9, 'dedupe_days': 3}))
    cfg = od.load_config(tmp_path)
    assert cfg['new_per_day'] == 5 and cfg['pause_min'] == 60 and cfg['max_emails_per_maker'] == 2 and cfg['dedupe_days'] == 21


def test_already_sent_today_reduces_the_cap(tmp_path):
    facts, db = world(35)
    L = led(tmp_path)
    for i in range(18):
        L.record_send({'at': od.iso(NOW), 'day': NOW.astimezone().strftime('%Y-%m-%d'), 'address': f'old{i}@z.com', 'maker': f'old{i}', 'kind': 'new', 'ok': True})
    plan = plan_with(tmp_path, facts, db, ledger=L)
    assert len(plan['new']) == 2


def test_address_without_source_url_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        od.check_provenance('sales@maker00.com', '')
    with pytest.raises(ValueError):
        od.check_provenance('sales@maker00.com', 'not a url')
    with pytest.raises(ValueError):
        od.check_provenance('someone@gmail.com', 'https://maker00.com/contact')
    od.check_provenance('sales@maker00.com', 'https://maker00.com/contact')
    facts, db = world(3)
    for c in db['contacts']:
        c['source_url'] = ''                              # database contact with no provenance
    plan = plan_with(tmp_path, facts, db)
    assert plan['new'] == []                              # and the official site gives nothing either (fetch returns 404)
    assert any('no public business address' in k for k in plan['skipped'])


def test_send_refuses_a_new_item_without_source_url(tmp_path):
    L = led(tmp_path)
    item = {'kind': 'new', 'maker': 'M', 'manufacturer': 'M', 'company_slug': 'm', 'address': 'sales@m.com', 'source_url': '', 'subject': 's',
            'html_file': str(tmp_path / 'a.html'), 'ask': 'generic', 'listings': []}
    sent = []
    r = od.stage_send(L, FakeHL(), {'new': [item], 'followups': []}, CFG, lambda: NOW, tmp_path, sender=lambda *a: sent.append(a) or (True, 'highlevel:x', 0),
                      sleep=lambda s: None, live=True)
    assert sent == [] and r['refused'][0]['why'].startswith('no source URL')


def test_suppressed_address_and_domain_are_skipped(tmp_path):
    facts, db = world(4)
    L = led(tmp_path)
    L.suppress('sales@maker00.com', 'UNSUBSCRIBE')
    L.suppress('maker01.com', 'REFUSAL (whole maker)')
    plan = plan_with(tmp_path, facts, db, ledger=L)
    got = {p['address'] for p in plan['new']}
    assert 'sales@maker00.com' not in got and 'sales@maker01.com' not in got and len(got) == 2
    assert sum(v for k, v in plan['skipped'].items() if k.startswith('suppressed')) == 2


def test_makers_in_registry_or_site_campaign_are_skipped(tmp_path):
    facts, db = world(4)
    facts.makers.add('Maker00 Robotics')
    facts.addresses['hello@maker01.com'] = [{'at': '2026-12-03', 'id': 'highlevel:x', 'subject': 's', 'maker': 'Maker01', 'slugs': []}]
    db['outreach'].append({'company_id': 'cid2', 'status': 'sent'})
    db['pilot'].append('maker03')
    plan = plan_with(tmp_path, facts, db)
    assert plan['new'] == []
    assert len(plan['skipped']) >= 3


def test_skips_addresses_and_domains_contacted_by_any_other_campaign(tmp_path):
    facts, db = world(6)
    recent = NOW - timedelta(days=5)
    hl = FakeHL([conv('a', 'sales@maker00.com', recent, tags=('gri', 'gri-price-request')),         # same address, other campaign
                 conv('b', 'info@maker01.com', recent, tags=('gri', 'gri-price-request')),         # same domain, other address
                 conv('c', 'sales@maker02.com', NOW - timedelta(days=40), tags=('gri',))])         # old: allowed
    plan = plan_with(tmp_path, facts, db, hl=hl)
    got = {p['address'] for p in plan['new']}
    assert 'sales@maker00.com' not in got and 'sales@maker01.com' not in got
    assert 'sales@maker02.com' in got and len(got) == 4
    assert plan['skipped']['contacted by another campaign in the last 21 days'] == 2


def test_skips_a_company_already_contacted_at_another_domain(tmp_path):
    facts, db = world(3)
    c = conv('z', 'contact@othername.com', NOW - timedelta(days=2), tags=('gri', 'gri-price-request'))
    c['companyName'] = 'Maker01'                                  # same company, another domain (pricing campaign)
    plan = plan_with(tmp_path, facts, db, hl=FakeHL([c]))
    assert {p['company_slug'] for p in plan['new']} == {'maker00', 'maker02'}
    assert plan['skipped']['contacted by another campaign in the last 21 days'] == 1
    assert od.name_match('Elite Robots', 'Elite Robots') and not od.name_match('DH', 'DH-Robotics') and od.name_match('Hubei Kofon', 'Kofon Transmission Hubei Kofon')


def test_press_desk_addresses_are_not_used(tmp_path):
    pages = {'https://www.acme.com': '<a href="/contact">c</a>', 'https://www.acme.com/contact': 'media@acme.com pr@acme.com press@acme.com'}
    assert od.discover_contact('https://www.acme.com', fake_fetch(pages)) is None
    pages['https://www.acme.com/contact'] += ' support@acme.com'
    assert od.discover_contact('https://www.acme.com', fake_fetch(pages))['address'] == 'support@acme.com'
    facts, db = world(1)
    db['contacts'][0].update({'address': 'pr@maker00.com', 'purpose': 'public relations'})
    assert plan_with(tmp_path, facts, db)['new'] == []


def test_highlevel_failure_while_planning_skips_safely(tmp_path):
    facts, db = world(3)
    plan = plan_with(tmp_path, facts, db, hl=FakeHL(fail=500))
    assert plan['new'] == []
    plan = plan_with(tmp_path, facts, db, hl=FakeHL(fail=429))
    assert plan['new'] == [] and plan['errors']


def test_inbound_reply_in_last_14_days_blocks_any_message(tmp_path):
    L = led(tmp_path)
    L.note_inbound('showyee@leadshine.com', NOW - timedelta(days=3), 'GRANT_CLAIM')
    assert 'inbound reply' in od.send_blockers(L, 'someone@leadshine.com', CFG, NOW, False) or od.send_blockers(L, 'someone@leadshine.com', CFG, NOW, False)
    L2 = led(tmp_path)
    L2.note_inbound('a@x.com', NOW - timedelta(days=3), 'QUESTION')
    assert 'inbound reply' in od.send_blockers(L2, 'b@x.com', CFG, NOW, False)
    assert od.send_blockers(L2, 'b@x.com', CFG, NOW + timedelta(days=12), False) == ''


def test_leadshine_live_thread_is_never_auto_messaged(tmp_path):
    L = led(tmp_path)
    assert 'live human thread' in od.send_blockers(L, 'store@leadshine.com', CFG, NOW + timedelta(days=60), False)


def test_max_two_emails_per_maker_and_24h_rule(tmp_path):
    L = led(tmp_path)
    L.record_send({'at': od.iso(NOW - timedelta(hours=3)), 'address': 'a@x.com', 'maker': 'x', 'ok': True})
    assert 'last 24 h' in od.send_blockers(L, 'a@x.com', CFG, NOW, True)
    L.record_send({'at': od.iso(NOW - timedelta(days=9)), 'address': 'b@x.com', 'maker': 'y', 'ok': True})
    L.record_send({'at': od.iso(NOW - timedelta(days=8)), 'address': 'b@x.com', 'maker': 'y', 'ok': True})
    assert 'maximum' in od.send_blockers(L, 'b@x.com', CFG, NOW, True)


def test_pool_excludes_registry_contacts_and_real_registry_facts():
    facts = od.Facts(od.load_registry(ROOT))
    assert facts.maker_contacted('Inspire Robots')
    assert facts.maker_contacted('Leadshine')
    assert facts.maker_contacted('Neuromeka')
    assert 'leadshine.com' in facts.domains and 'ghostrobotics.io' in facts.domains
    assert len(facts.issues) == 16                      # 10 of 2 Dec + 5 of 8 Dec + RealMan #1
    assert 'https://github.com/RealManRobot/Dev_Center/issues/1' in facts.issues
    assert 'https://github.com/FAIR-INNOVATION/frcobot_ros2/issues/40' in facts.issues
    pool = od.pending_pool(facts)
    assert len(pool) > 100 and len(pool[0]['pending']) >= len(pool[-1]['pending'])


# =====================================================================================================
# the two kinds of ask
# =====================================================================================================

def test_generic_email_is_scannable_bilingual_with_utm_and_unsubscribe():
    company = {'slug': 'acme', 'name_zh': '艾克米', 'country': 'CN'}
    pend = [{'slug': f'acme-r{i}', 'name': f'R{i}', 'category': 'arm'} for i in range(7)]
    spec = od.make_spec('generic', 'Acme', company, pend, 'sales@acme.cn', None, 7)
    assert len(spec['listings']) == 5 and spec['zh']
    h = od.oe.render_html(spec)
    assert 'reply STOP and we will not write again' in h and '回复 STOP' in h
    assert 'utm_source=outreach' in h and 'utm_medium=email' in h and 'utm_campaign=3d-permission-2026-12' in h and 'utm_content=acme' in h
    assert 'A) Yes: here is the official file' in h and 'B) No' in h and 'C) Please contact someone else' in h
    assert 'github.com/global-robot-index/robot-models' in h and 'not a request for endorsement' in h


def test_specific_ask_quotes_exact_pin_and_blocker():
    pin = 'a' * 40
    held = [{'slug': 'acme-x', 'name': 'X1', 'manufacturer': 'Acme', 'status': 'held_asset_rights', 'source': f'git:https://github.com/acme/desc@{pin}:urdf/x1.urdf',
             'blocker': 'Generic BSD declaration with TODO attribution and no full terms. Extra detail that is not quoted.'}]
    hf = od.held_facts(held)
    assert hf and hf['class'] == 'licence' and hf['pin'] == pin
    company = {'slug': 'acme', 'name_zh': None, 'country': 'US'}
    spec = od.make_spec('specific', 'Acme', company, [], 'info@acme.com', hf, 3)
    h = od.oe.render_html(spec)
    assert pin in h and 'urdf/x1.urdf' in h and 'Generic BSD declaration with TODO attribution and no full terms.' in h
    assert 'Extra detail' not in h and 'reply STOP' in h


def test_specific_ask_falls_back_when_facts_are_insufficient():
    pin = 'b' * 40
    assert od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_asset_rights', 'source': None, 'blocker': 'Licence unclear.'}]) is None
    assert od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_asset_rights', 'source': 'https://example.com/x', 'blocker': 'Licence unclear.'}]) is None
    assert od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_asset_rights', 'source': f'https://github.com/a/b/tree/{pin}/x', 'blocker': ''}]) is None
    # geometry holds cannot be unlocked by an answer
    assert od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_source_geometry', 'source': f'https://github.com/a/b/tree/{pin}/x', 'blocker': 'Licence fine.'}]) is None
    # a first sentence too long to quote verbatim
    long = 'The source differs ' + 'in many ways ' * 40 + 'from the listing.'
    assert od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_variant_identity', 'source': f'https://github.com/a/b/tree/{pin}/x', 'blocker': long}]) is None
    v = od.held_facts([{'slug': 's', 'name': 'n', 'status': 'held_variant_identity', 'source': f'https://github.com/a/b/tree/{pin}/x',
                        'blocker': 'Has complete Apache/BSD source closure but is the older generation.'}])
    assert v['class'] == 'variant'              # the licence is already clear: ask which file is the product, not for terms


def test_plan_uses_specific_ask_for_held_maker_and_generic_otherwise(tmp_path):
    pin = 'c' * 40
    held = {'slug': 'maker00-held', 'name': 'Held', 'manufacturer': 'Maker00 Robotics', 'category': 'arm', 'status': 'held_variant_identity',
            'source': f'git:https://github.com/maker00/desc@{pin}:a/b.urdf', 'blocker': 'The available model is the older generation and may not match the listing.', 'outreach': None}
    facts, db = world(2, extra_listings=[held])
    plan = plan_with(tmp_path, facts, db)
    kinds = {p['company_slug']: p['ask'] for p in plan['new']}
    assert kinds == {'maker00': 'specific', 'maker01': 'generic'}
    assert pin in Path(plan['new'][0]['html_file']).read_text()
    assert plan['new'][0]['held_source'] == f'maker00/desc@{pin}'


def test_followup_is_short_re_subject_with_unsubscribe(tmp_path):
    th = {'slug': 'acme', 'maker': 'Acme', 'first_at': '2026-12-03T10:00:00Z', 'listings': [('R0', f'{od.SITE}/en/robots/acme-r0')],
          'question': 'Q?', 'options': ['A) yes', 'B) no', 'C) other'], 'zh': None}
    h = od.render_followup(th)
    assert 'follow-up' in h and 'reply STOP' in h and 'utm_content=acme' in h and len(h) < 6000


# =====================================================================================================
# follow-up cadence
# =====================================================================================================

def _thread_ledger(tmp_path, first_days_ago, n_sends=1, addr='sales@acme.com'):
    L = led(tmp_path)
    L.d['makers']['acme'] = {'maker': 'Acme', 'manufacturer': 'Acme', 'address': addr, 'subject': 'Official 3D files for Acme robots — Global Robot Index',
                             'listings': [['R0', f'{od.SITE}/en/robots/acme-r0']], 'question': 'Q?', 'options': ['A) y', 'B) n', 'C) o']}
    for i in range(n_sends):
        L.record_send({'at': od.iso(NOW - timedelta(days=first_days_ago - i * 7)), 'address': addr, 'maker': 'acme', 'kind': 'new', 'ok': True})
    return L


def test_followup_waits_seven_days(tmp_path):
    empty = od.Facts({'queue': {'listings': []}})
    assert od.due_followups(_thread_ledger(tmp_path, 6), empty, CFG, NOW) == []
    due = od.due_followups(_thread_ledger(tmp_path, 7), empty, CFG, NOW)
    assert [t['slug'] for t in due] == ['acme']


def test_followup_stops_after_two_emails(tmp_path):
    empty = od.Facts({'queue': {'listings': []}})
    assert od.due_followups(_thread_ledger(tmp_path, 20, n_sends=2), empty, CFG, NOW) == []


def test_followup_not_sent_after_a_human_reply_but_after_an_autoreply(tmp_path):
    empty = od.Facts({'queue': {'listings': []}})
    L = _thread_ledger(tmp_path, 9)
    L.note_inbound('sales@acme.com', NOW - timedelta(days=2), 'QUESTION')
    assert od.due_followups(L, empty, CFG, NOW) == []
    L = _thread_ledger(tmp_path, 9)
    L.note_inbound('sales@acme.com', NOW - timedelta(days=8), 'AUTO_REPLY')
    assert len(od.due_followups(L, empty, CFG, NOW)) == 1


def test_followup_plan_uses_re_subject_and_same_address(tmp_path):
    facts, db = world(0)
    L = _thread_ledger(tmp_path, 8)
    plan = plan_with(tmp_path, facts, db, ledger=L)
    assert len(plan['followups']) == 1
    f = plan['followups'][0]
    assert f['subject'] == 'Re: Official 3D files for Acme robots — Global Robot Index' and f['address'] == 'sales@acme.com'


def test_legacy_followups_are_opt_in(tmp_path):
    reg = {'queue': {'listings': [{'slug': 'efort-a', 'name': 'A', 'manufacturer': 'Efort', 'status': 'manufacturer_source_requested', 'outreach': None}]},
           'out1203': [{'company': 'Efort', 'email': 'socialmedia@efort.com.cn', 'message_id': 'highlevel:1', 'attempted_at': '2026-12-03T08:00:00+00:00',
                        'subject': 'Official 3D files — Efort', 'slugs': ['efort-a']}]}
    facts = od.Facts(reg)
    L = led(tmp_path)
    assert od.due_followups(L, facts, CFG, NOW) == []
    cfg = {**CFG, 'followup_legacy': True}
    assert [t['address'] for t in od.due_followups(L, facts, cfg, NOW)] == ['socialmedia@efort.com.cn']
    L.record_send({'at': od.iso(NOW), 'address': 'socialmedia@efort.com.cn', 'maker': 'efort', 'kind': 'followup', 'ok': True})
    assert od.due_followups(L, facts, cfg, NOW + timedelta(days=30)) == []


def test_github_bump_once_after_14_days_of_silence(tmp_path):
    L = led(tmp_path)
    L.d['threads']['https://github.com/a/b/issues/1'] = {'repo': 'a/b', 'number': 1, 'state': 'open', 'posted': od.iso(NOW - timedelta(days=15))}
    L.d['threads']['https://github.com/a/c/issues/2'] = {'repo': 'a/c', 'number': 2, 'state': 'open', 'posted': od.iso(NOW - timedelta(days=13))}
    L.d['threads']['https://github.com/a/d/issues/3'] = {'repo': 'a/d', 'number': 3, 'state': 'open', 'posted': od.iso(NOW - timedelta(days=30)), 'last_inbound_at': 'x'}
    posted = []
    done = od.stage_bumps(L, CFG, NOW, gh_comment=lambda r, n, b: posted.append((r, n, b)))
    assert [p[:2] for p in posted] == [('a/b', 1)] and 'reply STOP' in posted[0][2] and len(done) == 1
    assert od.stage_bumps(L, CFG, NOW + timedelta(days=30), gh_comment=lambda *a: posted.append(a)) == [{'issue': 'https://github.com/a/c/issues/2'}]
    assert len(posted) == 2                                # a/b is never bumped twice; a/d had a reply


# =====================================================================================================
# C: send gates
# =====================================================================================================

def one_item(tmp_path, n=1):
    items = []
    for i in range(n):
        f = tmp_path / f'{i}.html'
        f.write_text('<p>x</p>')
        items.append({'kind': 'new', 'maker': f'M{i}', 'manufacturer': f'M{i}', 'company_slug': f'm{i}', 'address': f'sales@m{i}.com',
                      'source_url': f'https://m{i}.com/contact', 'subject': f's{i}', 'html_file': str(f), 'ask': 'generic', 'listings': [f'm{i}-r0']})
    return {'new': items, 'followups': []}


def run_send(tmp_path, plan, hl=None, now=NOW, live=True, sender=None, cfg=None, dry=False):
    calls, sleeps = [], []

    def default_sender(addr, subj, f, company):
        calls.append(addr)
        return True, f'highlevel:id{len(calls)}', 0
    L = led(tmp_path)
    r = od.stage_send(L, hl or FakeHL(), plan, cfg or CFG, lambda: now, tmp_path, sender=(lambda *a: (calls.append(a[0]), sender(*a))[1]) if sender else default_sender,
                      sleep=sleeps.append, live=live, dry=dry, tz=UTC)
    return r, calls, sleeps, L


def test_no_live_flag_means_no_send(tmp_path):
    r, calls, _, L = run_send(tmp_path, one_item(tmp_path, 3), live=None)     # live=None -> look at the real flag file in tmp_path
    assert calls == [] and 'LIVE flag absent' in r['skipped'] and L.d['sends'] == []
    (tmp_path / 'LIVE').write_text('')
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 3), live=None)
    assert len(calls) == 3


def test_dry_run_never_sends_even_with_live(tmp_path):
    (tmp_path / 'LIVE').write_text('')
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2), dry=True)
    assert calls == [] and r['skipped'] == 'dry run'


def test_pause_blocks_sending(tmp_path):
    (tmp_path / 'PAUSE').write_text('')
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2))
    assert calls == [] and 'PAUSE' in r['skipped']


def test_pause_appearing_mid_batch_stops_before_next_email(tmp_path):
    plan = one_item(tmp_path, 3)
    sent = []

    def sender(addr, subj, f, company):
        sent.append(addr)
        (tmp_path / 'PAUSE').write_text('')
        return True, 'highlevel:x', 0
    r, calls, _, _ = run_send(tmp_path, plan, sender=sender)
    assert len(sent) == 1 and 'PAUSE' in r['stopped']


def test_weekday_window():
    fri_early = datetime(2026, 12, 11, 9, 14, tzinfo=UTC)
    assert not od.in_send_window(fri_early, CFG, UTC)[0]
    assert od.in_send_window(datetime(2026, 12, 11, 9, 15, tzinfo=UTC), CFG, UTC)[0]
    assert od.in_send_window(datetime(2026, 12, 10, 12, 0, tzinfo=UTC), CFG, UTC)[0]
    assert not od.in_send_window(datetime(2026, 12, 11, 18, 0, tzinfo=UTC), CFG, UTC)[0]
    sat, sun = datetime(2026, 12, 12, 10, 0, tzinfo=UTC), datetime(2026, 12, 13, 10, 0, tzinfo=UTC)
    assert 'weekend' in od.in_send_window(sat, CFG, UTC)[1] and not od.in_send_window(sun, CFG, UTC)[0]


def test_no_sending_on_weekends(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2), now=datetime(2026, 12, 12, 10, 0, tzinfo=UTC))
    assert calls == [] and 'weekend' in r['skipped']


def test_global_guard_40_in_24h_from_any_campaign(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 3), hl=busy_hl(40))
    assert calls == [] and 'global guard' in r['skipped'] and r['guard']['out_24h'] == 40


def test_guard_counts_only_julien_not_newsletter_sender(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2), hl=busy_hl(45, frm='index@globalrobotindex.com'))
    assert len(calls) == 2 and r['guard']['out_24h'] == 0


def test_guard_leaves_only_the_headroom(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 5), hl=busy_hl(38))
    assert len(calls) == 2


def test_guard_ignores_messages_older_than_24h(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2), hl=busy_hl(60, hours=30))
    assert len(calls) == 2


def test_cannot_read_highlevel_means_no_send(tmp_path):
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 2), hl=FakeHL(fail=500))
    assert calls == [] and 'not sending' in r['skipped']


def test_stop_on_send_error_and_429(tmp_path):
    plan = one_item(tmp_path, 4)

    def failing(addr, subj, f, company):
        return False, 'NOT SENT (HTTP 429): too many', 1
    r, calls, _, L = run_send(tmp_path, plan, sender=failing)
    assert len(calls) == 1 and 'HTTP 429' in r['stopped'] and r['sent'] == []
    assert L.d['sends'][0]['ok'] is False

    def unsub(addr, subj, f, company):
        return False, 'NOT SENT: x unsubscribed or its address bounced (UNSUBSCRIBED)', 2
    r, calls, _, L = run_send(tmp_path, one_item(tmp_path, 4), sender=unsub)
    assert len(calls) == 1 and r['stopped'] and L.is_suppressed('sales@m0.com')


def test_bounce_rate_above_10_percent_stops_the_batch(tmp_path):
    hl = busy_hl(20)
    for e in list(hl.emails.values())[:3]:
        e['status'] = 'bounced'                      # 3 of 20 = 15% in 3 days
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 3), hl=hl)
    assert calls == [] and 'bounce guard' in r['skipped']
    hl = busy_hl(20)
    list(hl.emails.values())[0]['status'] = 'bounced'  # 5%: fine
    r, calls, _, _ = run_send(tmp_path, one_item(tmp_path, 3), hl=hl)
    assert len(calls) == 3


def test_pause_between_sends_is_60_to_180_seconds(tmp_path):
    r, calls, sleeps, _ = run_send(tmp_path, one_item(tmp_path, 6))
    assert len(calls) == 6 and len(sleeps) == 5 and all(60 <= s <= 180 for s in sleeps)


def test_send_records_highlevel_id_in_the_ledger(tmp_path):
    r, calls, _, L = run_send(tmp_path, one_item(tmp_path, 2))
    assert [s['highlevel'] for s in L.d['sends']] == ['highlevel:id1', 'highlevel:id2']
    assert L.d['sends'][0]['source_url'] == 'https://m0.com/contact' and L.d['makers']['m0']['address'] == 'sales@m0.com'
    rec = od.registry_record(L, NOW)
    assert len(rec['sends']) == 2


def test_sender_is_ghl_mail_only():
    src = (ROOT / 'ops' / 'outreach_daily.py').read_text()
    assert str(od.GHL_MAIL).endswith('data/pipeline/ghl_mail.py')
    for banned in ('smtplib', 'api.resend.com', 'sendgrid', 'playwright', 'selenium', 'webbrowser'):
        assert banned not in src.lower()
    assert src.count('ghl_mail.py') >= 1 and "'/conversations/messages'" not in src     # the job never POSTs a message itself


# =====================================================================================================
# A: classification and inbox
# =====================================================================================================

LEADSHINE = ('Hello Julien,\n\nNice to receive your mail.\n\nCould you please check some samples(pictures):\n\nWho provided this kind of file, what files were '
             'originally provided by other suppliers?\n\nThis should not hurt if it is a free service... approve the authorization if Leadshine does not have no problem.')


def test_grant_claim_is_quoted_never_verified_never_replied():
    c = od.classify(LEADSHINE, 'Re: FW: Permission to publish', 'showyee@leadshine.com')
    assert c['cls'] == 'GRANT_CLAIM'
    assert 'approve the authorization if Leadshine does not have no problem' in c['quote']
    assert 'GRANT_CLAIM' in od.NEVER_AUTO_REPLY and 'QUESTION' in od.NEVER_AUTO_REPLY and 'REFUSAL' in od.NEVER_AUTO_REPLY
    assert 'GRANT_CLAIM' in od.NEEDS_HUMAN
    L = led(Path('/tmp/none'))
    item = od.record_inbound(L, 'm1', 'hl', 'conv1', 'showyee@leadshine.com', 'showyee@leadshine.com', NOW, 'Re: x', LEADSHINE)
    assert item['cls'] == 'GRANT_CLAIM' and item['handled'] is False and 'verified' not in item
    # a grant means a human reply is waiting: nothing is sent to that domain for 14 days, no follow-up either
    assert od.send_blockers(L, 'other@leadshine.com', CFG, NOW + timedelta(days=1), True)


def test_courtesy_phrases_and_account_mails_are_not_grants():
    assert od.classify('If you continue to have problems, please feel free to contact us.')['cls'] != 'GRANT_CLAIM'
    assert od.classify('Hi Julien, A new account has been created for you. Click the url to activate your account.', 'Ghost Robotics user activation')['cls'] == 'AUTO_REPLY'


def test_classes():
    assert od.classify('Yes, you may publish the model under the BSD licence.')['cls'] == 'GRANT_CLAIM'
    assert od.classify('Unfortunately we cannot share these files.')['cls'] == 'REFUSAL'
    assert od.classify('Please remove me from your list. Unsubscribe.')['cls'] == 'UNSUBSCRIBE'
    assert od.classify('STOP')['cls'] == 'UNSUBSCRIBE'
    assert od.classify('Which robots do you mean exactly, and what format do you need?')['cls'] == 'QUESTION'
    assert od.classify('We are out of the office until 15 December.')['cls'] == 'AUTO_REPLY'
    assert od.classify('Your ticket number: 48213 has been created.')['cls'] == 'AUTO_REPLY'
    assert od.classify('Thanks for reaching out. We will get back to you soon.')['cls'] == 'AUTO_REPLY'
    assert od.classify('Delivery Status Notification (Failure)', 'Undeliverable: hello', 'mailer-daemon@x.com')['cls'] == 'BOUNCE'
    assert od.classify('550 5.1.1 user unknown: mailbox unavailable')['cls'] == 'BOUNCE'
    assert od.classify('Received, thanks.')['cls'] == 'OTHER'
    assert od.classify('anything', is_bot=True)['cls'] == 'AUTO_REPLY'


def test_our_own_quoted_unsubscribe_line_is_not_an_unsubscribe():
    body = ('Thanks, we will look.\n\nOn Wed, 9 Dec 2026, Julien wrote:\n> If you would rather not hear from us again, reply STOP and we will not write again.\n')
    assert od.classify(body)['cls'] != 'UNSUBSCRIBE'
    echo = ('Hello team,\nIf you would rather not hear from us again, reply STOP and we will not write again.\n\nThank you,\nJulien Gadea\nGlobal Robot Index\n')
    assert od.classify(echo)['cls'] == 'AUTO_REPLY'          # ticket systems echo our own mail


def msg_in(mid, at, body='', eid=None):
    return {'id': mid, 'dateAdded': at.isoformat().replace('+00:00', 'Z'), 'direction': 'inbound', 'messageType': 'TYPE_EMAIL', 'body': body,
            'meta': {'email': {'messageIds': [eid] if eid else [], 'subject': 'Re: Permission'}}}


def test_inbox_stage_classifies_suppresses_and_fetches_missing_bodies(tmp_path):
    t = NOW - timedelta(hours=5)
    hl = FakeHL(
        convs=[conv('c1', 'a@maker1.com', t, 'inbound'), conv('c2', 'b@maker2.com', t, 'inbound'), conv('c3', 'c@maker3.com', t, 'inbound'),
               conv('c4', 'd@maker4.com', t, 'inbound')],
        messages={'c1': [msg_in('m1', t, '<div>Please unsubscribe us.</div>')],
                  'c2': [msg_in('m2', t, '', 'e2')],                                            # body only via /conversations/messages/{id}
                  'c3': [msg_in('m3', t, 'Delivery failed', 'e3')],
                  'c4': [omsg('m4', t)]},                                                         # outbound: ignored
        emails={'e2': {'direction': 'inbound', 'from': 'B Person <b@maker2.com>', 'subject': 'Re: x', 'body': ''},
                'e3': {'direction': 'inbound', 'from': 'MAILER-DAEMON@x.com', 'subject': 'Undeliverable: x', 'body': 'Delivery failed'}},
        bodies={'m2': '<p>Yes, you may use the files under the MIT licence.</p>'})
    L = led(tmp_path)
    facts = od.Facts({'queue': {'listings': []}})
    r = od.stage_inbox(L, hl, facts, CFG, NOW, gh_api=lambda p: {})
    seen = L.d['inbox']['seen']
    assert seen['m1']['cls'] == 'UNSUBSCRIBE' and seen['m2']['cls'] == 'GRANT_CLAIM' and seen['m3']['cls'] == 'BOUNCE'
    assert 'MIT licence' in seen['m2']['quote'] and 'm4' not in seen
    assert L.is_suppressed('a@maker1.com') and L.is_suppressed('c@maker3.com') and not L.is_suppressed('b@maker2.com')
    assert L.is_suppressed('someone@maker1.com')            # unsubscribe covers the whole maker
    assert not L.is_suppressed('x@maker3.com')              # a bounce only the address
    assert seen['m2']['handled'] is False and seen['m1']['handled'] is True
    md = od.render_inbox(L, NOW)
    assert 'NEEDS AGENT/HUMAN (1)' in md and 'exact words: "Yes, you may use the files under the MIT licence."' in md
    # second pass: nothing new
    r2 = od.stage_inbox(L, hl, facts, CFG, NOW, gh_api=lambda p: {})
    assert r2['hl_new'] == 0


def test_inbox_stage_reads_github_comments_and_skips_ours(tmp_path):
    reg = {'queue': {'listings': []}, 'permissions': [{'url': 'https://github.com/o/r/issues/7', 'posted': '2026-12-02T04:23:33Z'}]}
    facts = od.Facts(reg)

    def gh(path):
        if path.endswith('/issues/7'):
            return {'state': 'open'}
        if '/comments' in path:
            return [{'id': 1, 'user': {'login': 'Jul010101', 'type': 'User'}, 'body': 'our question', 'created_at': '2026-12-02T04:23:33Z'},
                    {'id': 2, 'user': {'login': 'maker-dev', 'type': 'User'}, 'body': 'Apache-2.0 for everything in atom_urdf', 'created_at': '2026-12-09T01:00:00Z',
                     'html_url': 'https://github.com/o/r/issues/7#issuecomment-2'},
                    {'id': 3, 'user': {'login': 'stale[bot]', 'type': 'Bot'}, 'body': 'This issue is stale', 'created_at': '2026-12-09T02:00:00Z'}]
    L = led(tmp_path)
    r = od.stage_inbox(L, FakeHL(), facts, CFG, NOW, gh_api=gh)
    seen = L.d['inbox']['seen']
    assert 'gh:1' not in seen and seen['gh:2']['cls'] == 'GRANT_CLAIM' and seen['gh:3']['cls'] == 'AUTO_REPLY'
    assert L.d['threads']['https://github.com/o/r/issues/7']['human_reply_at'].startswith('2026-12-09')
    # a thread with a human reply is never bumped
    assert od.stage_bumps(L, CFG, NOW + timedelta(days=60), gh_comment=lambda *a: pytest.fail('bumped a thread that has a reply')) == []


def test_ack_marks_items_handled(tmp_path):
    L = led(tmp_path)
    od.record_inbound(L, 'm1', 'hl', 'c', 'a@x.com', 'a@x.com', NOW, 's', 'Could you send the file?')
    L.path = tmp_path / 'ledger.json'
    L.save()
    assert od.ack(['m1'], tmp_path) == 0
    assert od.Ledger(tmp_path / 'ledger.json').d['inbox']['seen']['m1']['handled'] is True


# =====================================================================================================
# address discovery: only published, role-based, same-domain, never guessed
# =====================================================================================================

PAGES = {
    'https://www.acme.com': '<html><a href="/about">About</a><a href="/en/contact-us">Contact</a><a href="https://other.com/contact">x</a>footer</html>',
    'https://www.acme.com/en/contact-us': ('<p>Sales: <a href="mailto:Sales@Acme.com">sales@acme.com</a></p><p>John: john.smith@acme.com</p>'
                                           '<p>x: info@other.com, boss@gmail.com, hr@acme.com, noreply@acme.com</p>'),
    'https://www.acme.com/about': 'Write to info [at] acme.com or call us',
}


def fake_fetch(pages):
    return lambda u: (200, pages[u]) if u in pages else (404, '')


def test_discovery_takes_the_published_role_address_and_records_the_page():
    r = od.discover_contact('https://www.acme.com', fake_fetch(PAGES))
    assert r['address'] == 'sales@acme.com' and r['source_url'] == 'https://www.acme.com/en/contact-us'


def test_discovery_never_guesses_or_accepts_personal_other_domain_or_freemail():
    pages = {'https://www.acme.com': '<a href="/contact">c</a>', 'https://www.acme.com/contact': 'john.smith@acme.com boss@gmail.com info@other.com hr@acme.com'}
    assert od.discover_contact('https://www.acme.com', fake_fetch(pages)) is None
    assert od.discover_contact('https://www.acme.com', fake_fetch({})) is None
    assert not od.accept_address('li.wei@acme.com', 'www.acme.com') and not od.accept_address('info@acme.com.evil.com', 'acme.com')
    assert od.accept_address('Sales.US@Acme.com', 'acme.com') and od.accept_address('info@shop.acme.com', 'www.acme.com')


def test_discovery_decodes_obfuscation_literally_present_on_page():
    key = 0x2b
    addr = 'info@acme.com'
    enc = f'{key:02x}' + ''.join(f'{ord(ch) ^ key:02x}' for ch in addr)
    pages = {'https://acme.com': f'<a class="__cf_email__" data-cfemail="{enc}">[email protected]</a>'}
    r = od.discover_contact('https://acme.com', fake_fetch(pages))
    assert r and r['address'] == 'info@acme.com' and r['source_url'] == 'https://acme.com'


def test_plan_records_origin_of_discovered_address(tmp_path):
    facts, db = world(1, with_contacts=False)
    db['companies'][0].update({'slug': 'acme', 'website': 'https://www.acme.com'})
    facts.listings = {l['slug']: l for l in facts.listings.values()}
    plan = plan_with(tmp_path, facts, db, fetch=fake_fetch(PAGES))
    p = plan['new'][0]
    assert p['address'] == 'sales@acme.com' and p['source_url'] == 'https://www.acme.com/en/contact-us' and p['origin'] == 'official site'


# =====================================================================================================
# D: watch
# =====================================================================================================

def test_licence_watch_flags_added_license_and_moved_branch(tmp_path):
    reg = {'queue': {'listings': [{'slug': 's', 'name': 'S', 'manufacturer': 'M', 'status': 'held_asset_licence',
                                   'source': f'git:https://github.com/o/r@{"d" * 40}:x.urdf', 'blocker': 'b', 'outreach': None}]}}
    facts = od.Facts(reg)
    state = {'files': [], 'head': 'h1', 'spdx': ''}

    def gh(path):
        if path == 'repos/o/r':
            return {'default_branch': 'main', 'license': {'spdx_id': state['spdx']} if state['spdx'] else None, 'pushed_at': 'x'}
        if path.startswith('repos/o/r/commits/'):
            return {'sha': state['head']}
        if path == 'repos/o/r/contents':
            return [{'name': n, 'type': 'file'} for n in state['files'] + ['README.md']]
        raise RuntimeError('missing ' + path)           # the other EXTRA_WATCH repos fail: errors recorded, not fatal
    L = led(tmp_path)
    r = od.stage_watch_licences(L, facts, NOW, gh=gh)
    assert r['changes'] == [] and L.d['watch']['repos']['o/r']['license_files'] == [] and r['errors']
    state.update({'files': ['LICENSE'], 'head': 'h2', 'spdx': 'Apache-2.0'})
    r = od.stage_watch_licences(L, facts, NOW + timedelta(days=7), gh=gh)
    whats = {c['what'] for c in r['changes']}
    assert 'LICENSE/NOTICE file added' in whats and 'default branch moved' in whats and any('licence detected' in w for w in whats)
    assert all(c['pin'] == 'd' * 40 for c in r['changes'] if c['repo'] == 'o/r')


def test_new_listing_watch_only_flags_never_builds(tmp_path):
    facts = od.Facts({'queue': {'listings': [{'slug': 'old', 'name': 'Old', 'manufacturer': 'Oldco', 'status': 'live'}]}})
    db = {'companies': [{'id': 'c1', 'name_en': 'Newbot Robotics', 'slug': 'newbot'}, {'id': 'c2', 'name_en': 'Oldco', 'slug': 'oldco'}],
          'robots': [{'slug': 'old', 'name_en': 'Old', 'company_id': 'c2'}, {'slug': 'new-1', 'name_en': 'N1', 'company_id': 'c1'},
                     {'slug': 'old-2', 'name_en': 'Old2', 'company_id': 'c2'}]}

    def gh(path):
        if path.startswith('search/repositories'):
            return {'items': [{'full_name': 'newbot-robotics/newbot_description', 'owner': {'login': 'newbot-robotics'}, 'default_branch': 'main',
                               'license': {'spdx_id': 'BSD-3-Clause'}},
                              {'full_name': 'random/newbot-fork', 'owner': {'login': 'random'}, 'default_branch': 'main', 'license': {'spdx_id': 'MIT'}}]}
        if '/git/trees/' in path:
            return {'tree': [{'path': 'urdf/n1.urdf'}, {'path': 'meshes/a.stl'}, {'path': 'README.md'}]}
        if '/commits/' in path:
            return {'sha': 'e' * 40}
        raise RuntimeError(path)
    L = led(tmp_path)
    r = od.stage_watch_listings(L, db, facts, NOW, gh=gh)
    assert {x['slug'] for x in r['new_listings']} == {'new-1', 'old-2'} and list(r['new_manufacturers']) == ['Newbot Robotics']
    assert len(r['flagged']) == 1 and r['flagged'][0]['repo'] == 'newbot-robotics/newbot_description' and r['flagged'][0]['pin'] == 'e' * 40
    # the same maker is not re-checked within a week
    assert od.stage_watch_listings(L, db, facts, NOW + timedelta(days=2), gh=gh)['checked'] == []


def test_status_markdown_lists_the_flags():
    s = {'state': 'completed', 'at': 'now', 'dry': True, 'live': False, 'paused': False, 'stages': {'D watch': {'status': 'ok', 'detail': 'x'}},
         'watch': {'flagged': [{'maker': 'Newbot', 'repo': 'a/b', 'pin': 'e' * 40, 'geometry_files': 3, 'licence': 'MIT', 'slugs': ['n1']}], 'licence_changes': []}}
    md = od.render_status(s)
    assert 'FLAG (possibly eligible, not built)' in md and 'LIVE flag: **no**' in md


# =====================================================================================================
# whole run: no LIVE => plan only; dry run persists nothing
# =====================================================================================================

def test_full_run_without_live_plans_but_sends_nothing_and_dry_persists_nothing(tmp_path, monkeypatch):
    facts, db = world(5)
    monkeypatch.setattr(od, 'load_db', lambda: db)
    monkeypatch.setattr(od, 'load_registry', lambda root=None: facts.reg)
    monkeypatch.setattr(od, 'HL', lambda: FakeHL())
    monkeypatch.setattr(od, 'gh_api_cli', lambda p: {} if 'comments' not in p else [])
    monkeypatch.setattr(od, 'stage_watch_licences', lambda *a, **k: {'checked': 0, 'changes': [], 'errors': [], 'baseline': 0})
    monkeypatch.setattr(od, 'stage_watch_listings', lambda *a, **k: {'new_listings': [], 'new_manufacturers': {}, 'checked': [], 'flagged': [], 'errors': []})
    monkeypatch.setattr(od, 'ghl_send', lambda *a: pytest.fail('must not send'))
    ns = type('A', (), {'dry': False, 'stages': '', 'force_watch': False})()
    monkeypatch.setattr(od, 'Fetcher', lambda: type('F', (), {'get': staticmethod(lambda u: (404, ''))})())
    run = od.Run(ns, tmp_path)
    run.execute()
    s = json.loads((tmp_path / 'status.json').read_text())
    assert s['live'] is False and len(s['plan']['new']) == 5 and 'LIVE flag absent' in s['send']['skipped']
    assert (tmp_path / 'status.md').exists() and (tmp_path / 'inbox.md').exists()
    assert json.loads((tmp_path / 'ledger.json').read_text())['sends'] == []
    ns.dry = True
    (tmp_path / 'ledger.json').unlink()
    od.Run(ns, tmp_path).execute()
    assert not (tmp_path / 'ledger.json').exists() and (tmp_path / 'status-dry.md').exists()


def test_plist_and_script_exist_and_parse():
    plist = (ROOT / 'ops' / 'com.gri.models.outreach.plist').read_text()
    assert 'com.gri.models.outreach' in plist and '<key>RunAtLoad</key>\n\t<false/>' in plist
    assert re.search(r'<key>Hour</key>\s*<integer>9</integer>\s*<key>Minute</key>\s*<integer>15</integer>', plist)
    sh = (ROOT / 'ops' / 'outreach_daily.sh').read_text()
    for word in ('install', 'uninstall', 'pause', 'resume', 'status', 'dry', 'run'):
        assert f'  {word})' in sh
    assert sh.count('touch "$STATE/LIVE"') == 1
    live_branch = sh.split('  live)')[1].split('  unlive)')[0]
    assert 'touch "$STATE/LIVE"' in live_branch                 # only the explicit `live` command creates the flag


def test_same_email_recorded_on_many_queue_rows_counts_once():
    out = {'message_id': 'highlevel:1', 'email': 'info@x.com', 'attempted_at': '2026-12-03T08:00:00+00:00'}
    reg = {'queue': {'listings': [{'slug': f'x-{i}', 'name': f'X{i}', 'manufacturer': 'X', 'status': 'manufacturer_source_requested', 'outreach': dict(out)} for i in range(4)]},
           'out1203': [{'company': 'X', 'email': 'info@x.com', 'message_id': 'highlevel:1', 'attempted_at': '2026-12-03T08:00:00+00:00', 'subject': 'S', 'slugs': ['x-0', 'x-1']}]}
    facts = od.Facts(reg)
    assert len(facts.addresses['info@x.com']) == 1 and facts.addresses['info@x.com'][0]['subject'] == 'S'


def test_ledger_is_persisted_after_every_email(tmp_path):
    saved = []
    L = led(tmp_path)
    od.stage_send(L, FakeHL(), one_item(tmp_path, 3), CFG, lambda: NOW, tmp_path, sender=lambda *a: (True, 'highlevel:z', 0), sleep=lambda s: None,
                  live=True, tz=UTC, persist=lambda: saved.append(len(L.d['sends'])))
    assert saved == [1, 2, 3]


def test_network_timeouts_become_hl_errors_after_retries(monkeypatch):
    monkeypatch.setattr(od.time, 'sleep', lambda s: None)
    calls = []

    def flaky(method, path, body=None):
        calls.append(path)
        if len(calls) < 3:
            raise TimeoutError('The read operation timed out')
        return 200, {'conversations': []}
    assert od.HL(flaky).get('/x') == {'conversations': []} and len(calls) == 3

    def dead(method, path, body=None):
        raise TimeoutError('t')
    with pytest.raises(od.HLError):
        od.HL(dead).get('/x')
