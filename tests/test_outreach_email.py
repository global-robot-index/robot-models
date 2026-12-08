"""Offline tests for ops/outreach_email.py: UTM builder, HTML/markdown structure, and every v2 spec of 2026-12-08.
Run: .venv/bin/python -m pytest -q tests/test_outreach_email.py"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ops'))
import outreach_email as oe  # noqa: E402

V2 = ROOT / 'docs' / 'requests' / '2026-12-08' / 'v2'
SPECS = sorted(V2.glob('*.json'))
VOID = {'br', 'hr', 'meta', 'img'}


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def utm_of(url):
    q = parse_qs(urlsplit(url).query)
    return {k: v[0] for k, v in q.items() if k.startswith('utm_')}


# --- UTM builder ----------------------------------------------------------------------------

def test_utm_without_query():
    u = oe.utm_url('https://globalrobotindex.com/en/robots/dobot-atom', 'dobot-atom')
    assert u == ('https://globalrobotindex.com/en/robots/dobot-atom?utm_source=outreach&utm_medium=email'
                 '&utm_campaign=3d-permission-2026-12&utm_content=dobot-atom')


def test_utm_with_query_and_fragment_keeps_both():
    u = oe.utm_url('https://globalrobotindex.com/en/robots/x?lang=zh&tab=3d#viewer', 'x')
    assert urlsplit(u).fragment == 'viewer'
    q = parse_qs(urlsplit(u).query)
    assert q['lang'] == ['zh'] and q['tab'] == ['3d'] and q['utm_content'] == ['x']
    assert u.count('?') == 1


def test_utm_replaces_existing_utm_not_other_keys():
    u = oe.utm_url('https://www.globalrobotindex.com/a?utm_source=old&ref=1', 's', medium='github-issue')
    assert utm_of(u)['utm_source'] == 'outreach' and utm_of(u)['utm_medium'] == 'github-issue'
    assert u.count('utm_source') == 1 and 'ref=1' in u


def test_utm_leaves_other_hosts_alone():
    for u in ('https://github.com/global-robot-index/robot-models', 'https://github.com/HebiRobotics/hebi-cad',
              'https://store.leadshine.com/pages/download-center', 'https://globalrobotindex.com.evil.example/x'):
        assert oe.utm_url(u, 's') == u


def test_tag_urls_keeps_trailing_punctuation():
    t = oe.tag_urls('See https://globalrobotindex.com/en/robots/a, and (https://github.com/global-robot-index/robot-models).', 'a', 'email')
    assert re.search(r'robots/a\?utm_source=outreach[^ ]*utm_content=a,', t)
    assert 'robot-models).' in t and 'robot-models?' not in t


# --- every spec -----------------------------------------------------------------------------

class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.hrefs, self.errors = [], [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
        self.hrefs += [v for k, v in attrs if k == 'href']

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            self.errors.append(tag)


def all_urls(text):
    return re.findall(r'https?://[^\s<>"`)\]]+', text)


@pytest.mark.parametrize('path', SPECS, ids=lambda p: p.name)
def test_spec_renders_with_structure_and_utm(path):
    spec = load(path)
    medium = oe.MEDIUM[spec['channel']]
    if spec['channel'] == 'email':
        out = oe.render_html(spec)
        c = Check()
        c.feed(out)
        assert not c.errors and not c.stack
        for must in ("What we&#x27;d like to show", 'One question', 'If someone else handles this', 'Julien Gadea', 'max-width:600px'):
            assert must in out
        assert '<b>' in out and 'font:bold 17px' in out
        links = c.hrefs
    else:
        out = oe.render_markdown(spec)
        for must in ("### What we'd like to show", '### One question', 'If someone else handles this', 'Julien Gadea'):
            assert must in out
        assert re.search(r'^- A\) ', out, re.M)
        links = [u for u in all_urls(out)]
    gri = [u.replace('&amp;', '&') for u in links if urlsplit(u.replace('&amp;', '&')).hostname in oe.GRI_HOSTS]
    assert gri
    for u in gri:
        d = utm_of(u)
        assert d == {'utm_source': 'outreach', 'utm_medium': medium, 'utm_campaign': oe.CAMPAIGN, 'utm_content': spec['slug']}, u
    assert spec.get('skip_who') or oe.LIBRARY in links
    assert not [u for u in links if 'github.com' in u and 'utm_' in u]
    # no bare globalrobotindex.com URL anywhere in the output (e.g. inside free text) without UTM
    for u in all_urls(out.replace('&amp;', '&')):
        if urlsplit(u).hostname in oe.GRI_HOSTS:
            assert 'utm_source=' in u, u
    assert 'options' in spec and 2 <= len(spec['options']) <= 3


def test_chinese_part_is_rendered_after_divider():
    spec = load(V2 / 'dobot-atom.json')
    md = oe.render_markdown(spec)
    assert '\n---\n' in md and '### 一个问题' in md and '补充' in md


def test_write_and_send_command(tmp_path):
    spec = load(V2 / 'ghost-robotics-vision-60.followup.json')
    files = oe.write(spec, tmp_path)
    assert [f.name for f in files] == ['ghost-robotics-vision-60.followup.html']
    cmd = oe.send_command(spec, tmp_path)
    assert '--to support@ghostrobotics.io' in cmd and '--html-file' in cmd and 'followup.html' in cmd and '--dry' not in cmd
    issue = load(V2 / 'dobot-atom.json')
    names = sorted(f.name for f in oe.write(issue, tmp_path))
    assert names == ['dobot-atom.issue-body.md', 'dobot-atom.issue.md']
    assert oe.send_command(issue, tmp_path).startswith('gh issue create --repo Dobot-Arm/dobot_atom_ros2')


def test_ghost_followup_is_short_and_references_first_email():
    spec = load(V2 / 'ghost-robotics-vision-60.followup.json')
    assert spec['skip_who'] and len(spec['preface']) == 2
    assert 'my email of 8 December' in spec['preface'][0] and 'No robot support is needed' in spec['preface'][0]
    assert 'model/CAD licensing' in spec['preface'][1]
    assert len(re.sub(r'<[^>]+>', ' ', oe.render_html(spec)).split()) < 220
