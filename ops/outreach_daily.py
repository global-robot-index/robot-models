"""Daily maker-outreach handoff job for the GRI 3D model library (launchd agent com.gri.models.outreach, 09:15).

  python ops/outreach_daily.py                 real run (sends ONLY when the LIVE flag exists, see below)
  python ops/outreach_daily.py --dry           same walk, but nothing is persisted (ledger, registry) and nothing is sent
  python ops/outreach_daily.py --stages a,b    only these stages (a inbox, b plan, c send, d watch)
  python ops/outreach_daily.py --ack ID|all    mark inbox item(s) as handled by a human/agent
  python ops/outreach_daily.py --force-watch   run the licence watch even if it ran in the last 6 days

State lives in ~/.local/share/gri-models/outreach/ (override: GRI_OUTREACH_HOME): ledger.json, inbox.md, status.md/json,
outreach.log, outbox/<date>/ (rendered emails of every plan), contact-cache.json, config.json (optional),
PAUSE (kill switch: the job exits at once), LIVE (sending switch: without it the job NEVER sends).

Stages, each failing safe on its own (an error in one never stops or loosens another):
  A inbox   HighLevel conversations + new comments on every GitHub issue we opened. Every inbound item is
            classified (GRANT_CLAIM, QUESTION, AUTO_REPLY, REFUSAL, BOUNCE, UNSUBSCRIBE, OTHER). A GRANT_CLAIM is only a
            quote, never a verified grant; GRANT_CLAIM / QUESTION / REFUSAL are never answered automatically.
            REFUSAL, UNSUBSCRIBE and BOUNCE suppress the address for good.
  B plan    up to 20 NEW makers a day (hard cap), then due follow-ups. Only makers with a business address that is in
            our database or literally published on the maker's own official site (source URL recorded; addresses are
            never guessed). Skips anyone contacted by ANY campaign in the last 21 days (HighLevel is searched by
            address and domain), anyone in our registry, anyone with an inbound reply in the last 14 days.
  C send    only with LIVE and without PAUSE, Mon-Fri from 09:15 local, 60-180 s between sends, only through
            data/pipeline/ghl_mail.py. Skipped when HighLevel shows 40 or more outbound emails from julien@ in 24 h
            (another campaign shares the sender). Stops at once on any send error, HTTP 429 or a bounce rate above
            10% over 3 days. Max 2 emails per maker ever; one follow-up after 7 days of silence; one GitHub bump
            comment after 14 days of silence.
  D watch   licence/default-branch changes of every held source repo, and published GRI listings/manufacturers that
            are not in the coverage queue yet. A fully eligible candidate is only FLAGGED in status.md.

The job never builds, reviews or publishes models, never opens a browser and never touches the website.
"""
from __future__ import annotations

import argparse
import fcntl
import html as htmllib
import json
import logging
import logging.handlers
import os
import random
import re
import shutil
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outreach_email as oe  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GRI = Path.home() / 'Projects' / 'GRI'
PIPELINE = GRI / 'data' / 'pipeline'
GHL_MAIL = PIPELINE / 'ghl_mail.py'
REL_WT = GRI / 'worktrees' / 'models-outreach-release'
HOME_DIR = Path(os.environ.get('GRI_OUTREACH_HOME') or Path.home() / '.local' / 'share' / 'gri-models' / 'outreach')
REGISTRY_OUT = 'registry/coverage-outreach-2026-12-10-daily.json'
LOCATION = 'nP3yOhjQ3tJAQP7T89eI'
SENDER = 'julien@globalrobotindex.com'
SITE = 'https://globalrobotindex.com'
LIBRARY = oe.LIBRARY
OUR_LOGIN = 'Jul010101'
UA = 'GlobalRobotIndexBot/1.0 (+https://globalrobotindex.com; read-only contact lookup)'

REGISTRY_FILES = {
    'queue': 'registry/coverage-queue.json',
    'permissions': 'registry/permissions.json',
    'out1203': 'registry/coverage-outreach-2026-12-03.json',
    'drafts1208': 'registry/coverage-outreach-2026-12-08-drafts.json',
    'sweep': 'registry/manufacturer-geometry-sweep-2026-12-07.json',
    'deep': 'registry/manufacturer-geometry-deep-2026-12-08.json',
    'continuation': 'registry/manufacturer-geometry-continuation-2026-12-08.json',
}

DEFAULTS = {
    'new_per_day': 20,           # hard cap 20 (see HARD_NEW)
    'followups_per_day': 10,
    'github_bumps_per_day': 3,
    'global_outbound_24h': 40,   # skip the send stage at or above this many outbound emails from julien@ in 24 h
    'dedupe_days': 21,
    'followup_days': 7,
    'issue_bump_days': 14,
    'reply_lock_days': 14,
    'max_emails_per_maker': 2,
    'bounce_rate_max': 0.10,
    'pause_min': 60,
    'pause_max': 180,
    'window_start': '09:15',
    'window_end': '18:00',
    'max_lookups': 70,           # makers examined for a public address per run
    'lookup_retry_days': 30,
    'inbox_lookback_days': 30,
    'followup_legacy': False,    # follow up the 3 Dec / 8 Dec emails sent before this job existed (opt-in)
}
HARD_NEW = 20
HARD_FOLLOWUPS = 15

SUBJECT_TAGS = ['gri-3d-permission', 'gri-3d-daily']
log = logging.getLogger('gri-outreach')


class Stop(Exception):
    """A safe stop of one stage (recorded, never fatal for the other stages)."""


class HLError(Exception):
    def __init__(self, msg, code=0):
        super().__init__(msg)
        self.code = code


# --- small helpers ----------------------------------------------------------------------------

def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def parse_dt(v) -> datetime | None:
    """ISO string or epoch milliseconds -> aware UTC datetime."""
    if v in (None, ''):
        return None
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, timezone.utc)
    s = str(v).replace('Z', '+00:00')
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        try:
            d = datetime.strptime(s[:10], '%Y-%m-%d')
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def read_json(p: Path, default=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def write_atomic(p: Path, text: str) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.tmp')
    tmp.write_text(text, encoding='utf-8')
    os.replace(tmp, p)


def write_json(p: Path, obj) -> None:
    write_atomic(p, json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=False) + '\n')


def nname(s: str | None) -> str:
    return re.sub(r'[^0-9a-z\u4e00-\u9fff]+', '', htmllib.unescape(s or '').lower())


def norm_addr(a: str) -> str:
    return (a or '').strip().lower()


def addr_domain(a: str) -> str:
    return norm_addr(a).rsplit('@', 1)[-1]


SECOND_LEVEL = {'co', 'com', 'org', 'net', 'gov', 'edu', 'ac', 'or', 'ne', 'go'}
FREE_MAIL = {'gmail.com', 'googlemail.com', 'outlook.com', 'hotmail.com', 'live.com', 'yahoo.com', 'icloud.com', 'me.com',
             'qq.com', 'foxmail.com', '163.com', '126.com', 'yeah.net', 'sina.com', 'sina.cn', 'sohu.com', '139.com',
             'aliyun.com', 'proton.me', 'protonmail.com', 'gmx.com', 'mail.com', 'yandex.com', 'naver.com', 'hanmail.net'}


def reg_domain(host: str) -> str:
    """Registrable domain, good enough for dedupe (a.b.co.uk -> b.co.uk, www.x.com -> x.com)."""
    h = (host or '').lower().strip('.')
    h = re.sub(r'^www\d*\.', '', h)
    parts = h.split('.')
    if len(parts) <= 2:
        return h
    if len(parts[-1]) == 2 and parts[-2] in SECOND_LEVEL:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def local_now() -> datetime:
    return utcnow().astimezone()


# --- config, kill switch, lock ----------------------------------------------------------------

def load_config(home: Path = None) -> dict:
    home = home or HOME_DIR
    cfg = dict(DEFAULTS)
    user = read_json(home / 'config.json', {}) or {}
    for k, v in user.items():
        if k in DEFAULTS and type(v) is type(DEFAULTS[k]):
            cfg[k] = v
    # Configuration may only be stricter than the hard limits, never looser.
    cfg['new_per_day'] = max(0, min(int(cfg['new_per_day']), HARD_NEW))
    cfg['followups_per_day'] = max(0, min(int(cfg['followups_per_day']), HARD_FOLLOWUPS))
    cfg['global_outbound_24h'] = min(int(cfg['global_outbound_24h']), DEFAULTS['global_outbound_24h'])
    cfg['max_emails_per_maker'] = min(int(cfg['max_emails_per_maker']), 2)
    cfg['pause_min'] = max(60, int(cfg['pause_min']))
    cfg['pause_max'] = max(cfg['pause_min'], int(cfg['pause_max']))
    cfg['dedupe_days'] = max(21, int(cfg['dedupe_days']))
    cfg['followup_days'] = max(7, int(cfg['followup_days']))
    cfg['reply_lock_days'] = max(14, int(cfg['reply_lock_days']))
    return cfg


def paused(home: Path = None) -> bool:
    return ((home or HOME_DIR) / 'PAUSE').exists()


def is_live(home: Path = None) -> bool:
    return ((home or HOME_DIR) / 'LIVE').exists()


def acquire_lock(home: Path = None):
    home = home or HOME_DIR
    home.mkdir(parents=True, exist_ok=True)
    f = open(home / 'outreach.lock', 'a+')
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    f.seek(0)
    f.truncate()
    f.write(f'{os.getpid()} {iso(utcnow())}\n')
    f.flush()
    return f


def in_send_window(now: datetime, cfg: dict | None = None, tz=None) -> tuple[bool, str]:
    """Mon-Fri, from 09:15 local (until the configured end). `now` is an aware datetime."""
    cfg = cfg or DEFAULTS
    loc = now.astimezone(tz) if tz else now.astimezone()
    if loc.weekday() >= 5:
        return False, f'weekend ({loc:%A})'
    hh, mm = map(int, cfg['window_start'].split(':'))
    eh, em = map(int, cfg['window_end'].split(':'))
    t = (loc.hour, loc.minute)
    if t < (hh, mm):
        return False, f'before {cfg["window_start"]} local ({loc:%H:%M})'
    if t >= (eh, em):
        return False, f'after {cfg["window_end"]} local ({loc:%H:%M})'
    return True, ''


# --- ledger ----------------------------------------------------------------------------------

class Ledger:
    """Everything the job remembers. One JSON file, written atomically; `persist=False` (dry run) keeps it in memory."""

    def __init__(self, path: Path | None, persist: bool = True):
        self.path, self.persist = path, persist
        self.d = (read_json(path, None) if path else None) or {}
        for k, v in (('version', 1), ('makers', {}), ('suppressed', {}), ('sends', []), ('inbox', {}), ('inbound', {}),
                     ('threads', {}), ('do_not_auto', {}), ('watch', {}), ('runs', [])):
            self.d.setdefault(k, v)
        self.d['inbox'].setdefault('seen', {})
        self.d['inbox'].setdefault('conv_cursor', {})
        self.d['inbox'].setdefault('gh_cursor', {})
        self.d['watch'].setdefault('repos', {})
        self.d['watch'].setdefault('listings', {})
        seed_do_not_auto(self)

    def save(self) -> None:
        if self.persist and self.path:
            write_json(self.path, self.d)

    # suppression
    def suppress(self, address: str, reason: str, source: str = '', at: datetime | None = None) -> None:
        a = norm_addr(address)
        if a and a not in self.d['suppressed']:
            self.d['suppressed'][a] = {'reason': reason, 'source': source, 'at': iso(at or utcnow())}

    def is_suppressed(self, address: str) -> str:
        a = norm_addr(address)
        s = self.d['suppressed']
        if a in s:
            return s[a]['reason']
        for dom in (addr_domain(a), reg_domain(addr_domain(a))):
            if dom in s:
                return s[dom]['reason']
        return ''

    def suppress_domain(self, domain: str, reason: str, source: str = '') -> None:
        self.suppress(domain, reason, source)

    # sends
    def record_send(self, rec: dict) -> None:
        self.d['sends'].append(rec)

    def sends_to(self, address: str) -> list:
        a = norm_addr(address)
        return [s for s in self.d['sends'] if norm_addr(s.get('address')) == a and s.get('ok', True)]

    def sends_for_maker(self, maker: str) -> list:
        return [s for s in self.d['sends'] if s.get('maker') == maker and s.get('ok', True)]

    # inbound
    def note_inbound(self, address: str, at: datetime | None, cls: str) -> None:
        if cls == 'BOUNCE' or not address:
            return
        dom = reg_domain(addr_domain(address))
        cur = self.d['inbound'].get(dom)
        at = at or utcnow()
        if not cur or at > (parse_dt(cur['at']) or at):
            self.d['inbound'][dom] = {'at': iso(at), 'class': cls, 'address': norm_addr(address)}

    def last_inbound(self, address: str) -> tuple[datetime | None, str]:
        e = self.d['inbound'].get(reg_domain(addr_domain(address)))
        return (parse_dt(e['at']), e['class']) if e else (None, '')

    def do_not_auto(self, address: str) -> str:
        return self.d['do_not_auto'].get(reg_domain(addr_domain(address)), '')


def seed_do_not_auto(led: Ledger) -> None:
    led.d['do_not_auto'].setdefault('leadshine.com', 'live human thread (DH116 series; we replied on 9 Dec, highlevel:RNRw03VVdoUZEW28injC): handled by hand')


# --- registry facts --------------------------------------------------------------------------

ISSUE_RE = re.compile(r'https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/issues/(\d+)')
EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')


def load_registry(root: Path = None) -> dict:
    root = root or ROOT
    return {k: read_json(root / v, {}) for k, v in REGISTRY_FILES.items()}


class Facts:
    """What the registry says about contacts already made, held sources and the pending pool."""

    def __init__(self, reg: dict):
        self.reg = reg
        q = reg.get('queue') or {}
        self.listings = {l['slug']: l for l in q.get('listings', [])}
        self.addresses: dict[str, list] = {}     # address -> [{'at','id','subject','maker'}]
        self.makers: set[str] = set()            # queue manufacturer names already contacted
        self.company_names: set[str] = set()
        self.issues: dict[str, dict] = {}        # url -> {repo, number, maker, posted}
        self._scan()

    def _add_email(self, addr, at, mid, subject, maker, slugs=()):
        a = norm_addr(addr)
        if not a:
            return
        rows = self.addresses.setdefault(a, [])
        same = next((r for r in rows if mid and r['id'] == mid), None)
        if same:                                    # the same email recorded on several queue rows / files
            same['subject'] = same['subject'] or subject
            same['slugs'] = sorted(set(same['slugs']) | set(slugs or ()))
        else:
            rows.append({'at': at, 'id': mid, 'subject': subject, 'maker': maker, 'slugs': list(slugs or ())})
        if maker:
            self.company_names.add(nname(maker))
        for s in slugs or ():
            m = (self.listings.get(s) or {}).get('manufacturer')
            if m:
                self.makers.add(m)

    def _add_issue(self, url, maker='', posted='', slugs=()):
        m = ISSUE_RE.search(url or '')
        if not m:
            return
        key = f'https://github.com/{m.group(1)}/issues/{m.group(2)}'
        e = self.issues.setdefault(key, {'url': key, 'repo': m.group(1), 'number': int(m.group(2)), 'maker': maker, 'posted': posted})
        e['maker'] = e['maker'] or maker
        e['posted'] = e['posted'] or posted
        if maker:
            self.company_names.add(nname(maker))
        for s in slugs or ():
            mm = (self.listings.get(s) or {}).get('manufacturer')
            if mm:
                self.makers.add(mm)

    def _scan(self) -> None:
        for l in self.listings.values():
            o = l.get('outreach')
            if not o:
                continue
            self.makers.add(l['manufacturer'])
            if isinstance(o, str):
                self._add_issue(o, l['manufacturer'])
            elif isinstance(o, dict):
                if o.get('email'):
                    self._add_email(o['email'], o.get('attempted_at'), o.get('message_id'), None, l['manufacturer'])
                if o.get('url'):
                    self._add_issue(o['url'], l['manufacturer'], o.get('posted') or '')
        for p in self.reg.get('permissions') or []:
            self._add_issue(p.get('url', ''), '', p.get('posted') or '')
        for r in self.reg.get('out1203') or []:
            self._add_email(r.get('email'), r.get('attempted_at'), r.get('message_id'), r.get('subject'), r.get('company'), r.get('slugs'))
        d = self.reg.get('drafts1208') or {}
        for r in d.get('requests', []):
            if r.get('state') != 'sent':
                continue
            if r.get('channel') == 'email':
                self._add_email(r.get('to'), r.get('sent_at'), r.get('sent_ref'), r.get('subject'), r.get('maker'), r.get('slugs'))
            else:
                self._add_issue(r.get('sent_ref', ''), r.get('maker'), r.get('sent_at') or '', r.get('slugs'))
        for f in d.get('followups', []):
            if f.get('to'):
                self._add_email(f['to'], f.get('date'), f.get('highlevel'), None, f.get('maker'))
            if f.get('url'):
                self._add_issue(f['url'], f.get('maker', ''), f.get('date') or '')
        for r in d.get('replies', []):
            m = EMAIL_RE.search(r.get('from', ''))
            if r.get('our_reply') and m:
                self._add_email(m.group(0), r.get('date'), r.get('our_reply'), None, r.get('maker'))
        ex = d.get('excluded') or {}
        for n in ex.get('already_contacted', []):
            self.company_names.add(nname(re.split(r'[ (]', n, 1)[0]))
            self.company_names.add(nname(n))

    @property
    def domains(self) -> set[str]:
        return {reg_domain(addr_domain(a)) for a in self.addresses}

    def maker_contacted(self, manufacturer: str, company: dict | None = None) -> str:
        if manufacturer in self.makers:
            return 'in registry (queue outreach / request records)'
        names = {nname(manufacturer)}
        if company:
            names |= {nname(company.get(k)) for k in ('name_en', 'short_name', 'name_zh')}
        names.discard('')
        for n in names:
            if n in self.company_names:
                return 'already contacted (registry name list)'
            for c in self.company_names:
                if len(c) >= 5 and len(n) >= 5 and (c == n or (c in n and len(c) / len(n) > 0.6) or (n in c and len(n) / len(c) > 0.6)):
                    return 'already contacted (registry name list)'
        return ''


# --- sources of held listings (specific asks, watch) -------------------------------------------

SRC_GIT = re.compile(r'^git:https://github\.com/([^@/]+/[^@/]+)@([0-9a-f]{40}):(.*)$')
SRC_TREE = re.compile(r'^https://github\.com/([^/]+/[^/]+)/tree/([0-9a-f]{40})(?:/(.*))?$')
SRC_REPO = re.compile(r'^https://github\.com/([^/]+/[^/#?]+)/?$')
HELD_ASK = ('held_asset_rights', 'held_asset_licence', 'held_variant_identity')
HELD_ALL = HELD_ASK + ('held_source_geometry',)


def parse_source(s: str | None) -> tuple[str, str, str] | None:
    """-> (owner/repo, 40-hex pin, path) or None when the registry gives no exact pin."""
    for rx in (SRC_GIT, SRC_TREE):
        m = rx.match((s or '').strip())
        if m:
            return m.group(1), m.group(2), (m.group(3) or '')
    return None


def first_sentence(text: str, limit: int = 320) -> str:
    t = re.sub(r'\s+', ' ', text or '').strip()
    m = re.match(r'(.+?[.!?])(\s|$)', t)
    s = m.group(1) if m else t
    return s if 0 < len(s) <= limit else ''


def held_facts(listings: list[dict]) -> dict | None:
    """Facts for a SPECIFIC ask from a maker's held listings, or None when they are not sufficient.
    Needs an exact repo@pin from the registry and a blocker whose first sentence (<= 320 chars) we can quote verbatim.
    Licence/rights holds ask for the terms, variant/identity holds ask which official file is the listed product.
    Geometry holds are not answerable by a reply, so they never produce a specific ask."""
    for l in listings:
        if l.get('status') not in HELD_ASK:
            continue
        src = parse_source(l.get('source'))
        sent = first_sentence(l.get('blocker') or '')
        if not (src and sent):
            continue
        cls = 'variant' if l['status'] == 'held_variant_identity' else 'licence'
        repo, pin, path = src
        return {'class': cls, 'slug': l['slug'], 'name': l['name'], 'repo': repo, 'pin': pin, 'path': path, 'blocker': sent}
    return None


# --- HighLevel client -------------------------------------------------------------------------

class HL:
    """Thin read client over ghl_mail.call. Any non-2xx answer raises HLError (429 -> code 429)."""

    def __init__(self, call=None):
        if call is None:
            sys.path.insert(0, str(PIPELINE))
            import ghl_mail  # noqa: PLC0415
            call = ghl_mail.call
        self._call = call
        self._email_cache: dict = {}
        self._msg_cache: dict = {}

    def get(self, path: str) -> dict:
        for attempt in range(3):
            try:
                status, r = self._call('GET', path)
                break
            except (TimeoutError, OSError, ValueError) as e:       # network trouble or a non-JSON answer: retry, then report
                if attempt == 2:
                    raise HLError(f'HighLevel unreachable ({type(e).__name__}: {str(e)[:80]})') from e
                time.sleep(2 * (attempt + 1))
        if status == 429:
            raise HLError('HighLevel HTTP 429', 429)
        if status >= 300:
            raise HLError(f'HighLevel HTTP {status}: {json.dumps(r)[:160]}', status)
        return r

    def conversations(self, since: datetime, pages: int = 12, query: str = '') -> list[dict]:
        out, after = [], None
        for _ in range(pages):
            q = f'/conversations/search?locationId={LOCATION}&sortBy=last_message_date&sort=desc&limit=100'
            if query:
                q += '&query=' + urllib.parse.quote(query)
            if after:
                q += f'&startAfterDate={after}'
            page = self.get(q).get('conversations') or []
            out += page
            if len(page) < 100:
                break
            after = page[-1].get('lastMessageDate')
            if parse_dt(after) and parse_dt(after) < since:
                break
        return [c for c in out if (parse_dt(c.get('lastMessageDate')) or since) >= since]

    def search(self, query: str) -> list[dict]:
        return self.get(f'/conversations/search?locationId={LOCATION}&query={urllib.parse.quote(query)}&limit=50').get('conversations') or []

    def messages(self, conv_id: str) -> list[dict]:
        if conv_id not in self._msg_cache:
            r = self.get(f'/conversations/{conv_id}/messages?limit=50').get('messages') or {}
            self._msg_cache[conv_id] = r.get('messages', []) if isinstance(r, dict) else r
        return self._msg_cache[conv_id]

    def message(self, mid: str) -> dict:
        return self.get(f'/conversations/messages/{mid}').get('message') or {}

    def email(self, mid: str) -> dict:
        if mid not in self._email_cache:
            try:
                self._email_cache[mid] = self.get(f'/conversations/messages/email/{mid}').get('emailMessage') or {}
            except HLError as e:
                if e.code == 429:
                    raise
                self._email_cache[mid] = {}
        return self._email_cache[mid]


def msg_direction(m: dict) -> str:
    meta = m.get('meta') if isinstance(m.get('meta'), dict) else {}
    return (m.get('direction') or (meta.get('email') or {}).get('direction') or '').lower()


def msg_email_ids(m: dict) -> list[str]:
    meta = m.get('meta') if isinstance(m.get('meta'), dict) else {}
    return list((meta.get('email') or {}).get('messageIds') or [])


# --- text handling and classification ---------------------------------------------------------

class _Text(HTMLParser):
    BLOCK = {'br', 'p', 'div', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'table', 'ul', 'ol', 'blockquote', 'hr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ('style', 'script', 'head'):
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in ('style', 'script', 'head'):
            self.skip = max(0, self.skip - 1)
        if tag in self.BLOCK:
            self.out.append('\n')

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(s: str) -> str:
    if not s:
        return ''
    if '<' in s and '>' in s:
        p = _Text()
        try:
            p.feed(s)
            s = ''.join(p.out)
        except Exception:  # noqa: BLE001 - malformed HTML: strip tags crudely
            s = re.sub(r'<[^>]+>', ' ', s)
    s = htmllib.unescape(s).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    return re.sub(r'\n\s*\n+', '\n\n', s).strip()


QUOTE_CUT = re.compile(
    r'^\s*(On .{4,200}wrote:|Le .{4,200}a écrit|在.{2,120}写道|-{2,}\s*(Original Message|Forwarded|原始邮件|转发)|From:\s|发件人[:：]|'
    r'_{5,}|Sent from my |发自我的)', re.I)
UNSUB_LINE = re.compile(r'if you would rather not hear from us again, reply stop and we will not write again\.?|'
                        r'如果您不希望再收到我们的邮件，请回复 STOP（reply STOP），我们不会再联系您。', re.I)


def strip_quoted(text: str) -> str:
    keep = []
    for ln in text.splitlines():
        if QUOTE_CUT.match(ln):
            break
        if ln.lstrip().startswith('>'):
            continue
        keep.append(ln)
    return '\n'.join(keep).strip()


STRONG_AUTO = re.compile(
    r'automatic(ally)?[ -]?(reply|response|generated)|auto[- ]?(reply|response)|autoreply|out of (the )?office|out-of-office|'
    r'away from (my|the) (desk|office)|on (annual )?leave|on vacation|do not reply to this|no-?reply|'
    r'(ticket|case|request)\s*(number|no\.?|#|id)\s*[:#]?\s*\w*\d|your (ticket|request) (has been|was) (received|created|logged)|'
    r'自动回复|自动回覆|休假|外出|非工作时间|autoresponder|vacation (reply|responder)|activate your account|user activation|account has been created|password reset', re.I)
WEAK_AUTO = re.compile(r'thank(s| you) for (contacting|reaching out|your (e-?mail|message|inquiry|enquiry))|we (have )?received your|'
                       r'will (get|be) back to you|已收到您的|感谢您的来信|感谢您的邮件|我们会尽快回复', re.I)
BOUNCE_SUBJ = re.compile(r'undeliver|delivery status notification|mail delivery (failed|subsystem)|returned mail|delivery (has )?failed|'
                         r'failure notice|address not found|could not be delivered|退信|投递失败|邮件退回|系统退信', re.I)
BOUNCE_BODY = re.compile(r'\b5\.[0-9]\.[0-9]\b|user unknown|mailbox (unavailable|not found|full)|recipient address rejected|'
                         r'no such user|does not exist|couldn.?t be delivered|550 ', re.I)
UNSUB_RX = re.compile(r'^\s*(stop|unsubscribe|remove me)\b|\bunsubscribe\b|remove (me|us) from|do not (contact|email|write)|don.?t (contact|email|write)|'
                      r'stop (emailing|sending|writing|contacting)|take (me|us) off|opt[- ]?out|退订|取消订阅|不要再(发|联系)|请勿再', re.I | re.M)
REFUSAL_RX = re.compile(
    r'(?:not|never) (?:able|permitted|allowed|possible|authori[sz]ed|willing) to|(?:cannot|can.?t|unable to|won.?t) (?:grant|allow|permit|share|provide|authori[sz]e|give|release)|'
    r'do(?:es)? not (?:allow|permit|authori[sz]e|grant|share|provide)|we decline|\bdeclined?\b|\bregret\b|unfortunately|no permission|'
    r'not interested|\brefuse|prohibit|not for (?:public|external)|confidential|proprietary|'
    r'不同意|不允许|不能提供|无法提供|不予|拒绝|不便|恕|抱歉|很遗憾|不对外|保密')
GRANT_RX = re.compile(
    r'permission (?:is |has been )?granted|(?:you|youre|you.re) (?:may|can|are (?:free|allowed|permitted|welcome))|'
    r'we (?:(?:hereby )?grant|allow|permit|authori[sz]e|approve|agree|consent|give you permission)|free to (?:use|publish|share)|'
    r'approv(?:e|ed|al)|no (?:problem|objection|issue)|go ahead|licen[sc]ed under|\b(?:BSD|MIT|Apache|GPL|CC[- ]?BY)[\w .-]*licen|'
    r'\b(?:apache[- ]?2(?:\.0)?|mit|bsd(?:[- ][23][- ]clause)?|cc[- ]?by(?:[- ]\d\.\d)?|cc0|gpl[- ]?v?\d?)\b|'
    r'^\s*(?:yes|option a|a\))\b|\bis ok\b|\bokay to\b|同意|授权|许可|可以(?:使用|发布|公开|转换)|没问题|批准|允许', re.I | re.M)
QUESTION_RX = re.compile(r'[?？]|\b(?:could|can|would) you (?:please )?\w+|\bplease (?:send|provide|share|clarify|confirm|check|tell)\b|'
                         r'请问|能否|是否|请提供|请告知|请确认|可以.{0,6}吗', re.I)


def sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?。！？])\s+|\n+', text)
    return [p.strip() for p in parts if p.strip()]


def matched_sentences(text: str, rx: re.Pattern, limit: int = 3, cap: int = 420) -> str:
    out = [s for s in sentences(text) if rx.search(s)]
    q = ' '.join(out[:limit])
    return q[:cap]


def classify(text: str, subject: str = '', sender: str = '', is_bot: bool = False) -> dict:
    """-> {'cls', 'signals', 'quote'}. Order: BOUNCE, strong AUTO_REPLY, echo of our own mail, UNSUBSCRIBE, REFUSAL,
    GRANT_CLAIM, weak AUTO_REPLY, QUESTION, OTHER. A GRANT_CLAIM is a claim only: `quote` holds the exact words."""
    raw = text or ''
    body = UNSUB_LINE.sub(' ', strip_quoted(raw))
    head = body[:2500]
    sig = []
    local = norm_addr(sender).split('@')[0]
    if local in ('mailer-daemon', 'postmaster') or BOUNCE_SUBJ.search(subject or '') or \
            (BOUNCE_BODY.search(head[:1500]) and re.search(r'deliver|rejected|undeliver|mailbox|退信', head[:1500], re.I)):
        return {'cls': 'BOUNCE', 'signals': ['bounce'], 'quote': head[:300]}
    if is_bot or STRONG_AUTO.search((subject or '') + '\n' + head[:1500]):
        return {'cls': 'AUTO_REPLY', 'signals': ['auto'], 'quote': head[:300]}
    if re.search(r'Julien Gadea\s*\n?\s*Global Robot Index', body):
        return {'cls': 'AUTO_REPLY', 'signals': ['echo of our own email'], 'quote': head[:200]}
    if UNSUB_RX.search(head):
        return {'cls': 'UNSUBSCRIBE', 'signals': ['unsubscribe'], 'quote': matched_sentences(head, UNSUB_RX)}
    grant, refuse, question = GRANT_RX.search(head), REFUSAL_RX.search(head), QUESTION_RX.search(head)
    if grant:
        sig.append('grant')
    if refuse:
        sig.append('refusal')
    if question:
        sig.append('question')
    if refuse:
        return {'cls': 'REFUSAL', 'signals': sig, 'quote': matched_sentences(head, REFUSAL_RX)}
    if grant:
        return {'cls': 'GRANT_CLAIM', 'signals': sig, 'quote': matched_sentences(head, GRANT_RX)}
    if WEAK_AUTO.search(head) and len(head) < 900:
        return {'cls': 'AUTO_REPLY', 'signals': ['auto (weak)'], 'quote': head[:300]}
    if question:
        return {'cls': 'QUESTION', 'signals': sig, 'quote': matched_sentences(head, QUESTION_RX)}
    return {'cls': 'OTHER', 'signals': sig, 'quote': head[:300]}


NEEDS_HUMAN = ('GRANT_CLAIM', 'QUESTION', 'REFUSAL', 'OTHER')
NEVER_AUTO_REPLY = ('GRANT_CLAIM', 'QUESTION', 'REFUSAL')
SUPPRESSING = ('REFUSAL', 'UNSUBSCRIBE', 'BOUNCE')


# --- stage A: inbox ---------------------------------------------------------------------------

def newsletter_only(tags: list[str]) -> bool:
    t = set(tags or [])
    return 'gri-newsletter' in t and not (t & {'gri-3d-permission', 'gri-maker', 'gri-price-request', 'gri-price-index-press'}) \
        and not any(x.startswith('gri-') and x not in ('gri-newsletter', 'gri-qualified') for x in t)


def record_inbound(led: Ledger, mid: str, source: str, thread: str, address: str, sender: str, at: datetime | None,
                   subject: str, text: str, is_bot: bool = False, extra: dict | None = None) -> dict:
    c = classify(text, subject, sender, is_bot)
    item = {'id': mid, 'source': source, 'thread': thread, 'address': norm_addr(address), 'from': sender,
            'at': iso(at) if at else '', 'subject': (subject or '')[:200], 'cls': c['cls'], 'signals': c['signals'],
            'quote': c['quote'], 'handled': c['cls'] not in NEEDS_HUMAN, 'noted_at': iso(utcnow())}
    if extra:
        item.update(extra)
    led.d['inbox']['seen'][mid] = item
    if '@' in (address or ''):
        led.note_inbound(address, at, c['cls'])
    if c['cls'] in SUPPRESSING and source == 'hl':
        m = EMAIL_RE.search(sender or '')
        for a in {norm_addr(address), norm_addr(m.group(0) if m else '')}:
            if '@' not in a or a.split('@')[0] in ('mailer-daemon', 'postmaster'):
                continue
            led.suppress(a, c['cls'], f'{source}:{mid}', at)
            if c['cls'] in ('REFUSAL', 'UNSUBSCRIBE'):
                led.suppress(reg_domain(addr_domain(a)), c['cls'] + ' (whole maker)', f'{source}:{mid}', at)
    return item


def stage_inbox(led: Ledger, hl: HL, facts: Facts, cfg: dict, now: datetime, gh_api=None) -> dict:
    res = {'hl_new': 0, 'gh_new': 0, 'classes': {}, 'errors': [], 'conversations': 0}
    since = now - timedelta(days=cfg['inbox_lookback_days'])
    # HighLevel
    try:
        convs = hl.conversations(since)
        res['conversations'] = len(convs)
        cursor = led.d['inbox']['conv_cursor']
        for c in convs:
            last = c.get('lastMessageDate') or 0
            if cursor.get(c['id']) and last <= cursor[c['id']]:
                continue
            try:
                for m in hl.messages(c['id']):
                    mid = m.get('id')
                    if not mid or mid in led.d['inbox']['seen'] or msg_direction(m) != 'inbound':
                        continue
                    if (m.get('messageType') or '') not in ('TYPE_EMAIL', ''):
                        continue
                    at = parse_dt(m.get('dateAdded'))
                    if at and at < since:
                        continue
                    meta = (m.get('meta') or {}).get('email') or {} if isinstance(m.get('meta'), dict) else {}
                    subject, sender, body = meta.get('subject', ''), '', m.get('body') or ''
                    full = {}
                    if not body:
                        full = hl.message(mid)
                        body = full.get('body') or ''
                        subject = ((full.get('meta') or {}).get('email') or {}).get('subject') or subject
                    for eid in msg_email_ids(m):
                        em = hl.email(eid)
                        if em and (em.get('direction') or '').lower() == 'inbound':
                            sender = em.get('from') or sender
                            subject = em.get('subject') or subject
                            body = body or em.get('body') or ''
                            break
                    if not body and (c.get('lastMessageDirection') == 'inbound') and parse_dt(c.get('lastMessageDate')) == at:
                        body = c.get('lastMessageBody') or ''
                    text = html_to_text(body)
                    item = record_inbound(led, mid, 'hl', c['id'], c.get('email') or '', sender or c.get('email') or '', at, subject, text,
                                          extra={'conversation': c['id'], 'newsletter': newsletter_only(c.get('tags'))})
                    res['hl_new'] += 1
                    res['classes'][item['cls']] = res['classes'].get(item['cls'], 0) + 1
                cursor[c['id']] = last
            except HLError as e:
                if e.code == 429:
                    raise
                res['errors'].append(f'conversation {c["id"]}: {e}')
    except HLError as e:
        res['errors'].append(f'HighLevel: {e}')
    # GitHub issues
    try:
        gh = gh_api or gh_api_cli
        for url, iss in sorted(facts.issues.items()):
            repo, num = iss['repo'], iss['number']
            try:
                info = gh(f'repos/{repo}/issues/{num}')
                t = led.d['threads'].setdefault(url, {'repo': repo, 'number': num, 'maker': iss.get('maker', ''), 'posted': iss.get('posted', '')})
                prev_state = t.get('state')
                t['state'] = info.get('state')
                t['last_checked'] = iso(now)
                if info.get('state') == 'closed' and prev_state not in (None, 'closed'):
                    mid = f'gh-closed:{repo}#{num}'
                    led.d['inbox']['seen'][mid] = {'id': mid, 'source': 'gh', 'thread': url, 'address': '', 'from': '', 'at': iso(now),
                                                   'subject': f'{repo}#{num} was closed', 'cls': 'OTHER', 'signals': ['closed'],
                                                   'quote': 'The issue was closed (read the closing comment).', 'handled': False, 'noted_at': iso(now)}
                last_seen = led.d['inbox']['gh_cursor'].get(url, 0)
                comments, page = [], 1
                while page <= 5:
                    batch = gh(f'repos/{repo}/issues/{num}/comments?per_page=100&page={page}') or []
                    comments += batch
                    if len(batch) < 100:
                        break
                    page += 1
                top = last_seen
                for cm in comments:
                    cid = int(cm['id'])
                    top = max(top, cid)
                    login = (cm.get('user') or {}).get('login', '')
                    if login == OUR_LOGIN:
                        continue
                    key = f'gh:{cid}'
                    if key in led.d['inbox']['seen']:
                        continue
                    at = parse_dt(cm.get('created_at'))
                    item = record_inbound(led, key, 'gh', url, '', login, at, f'{repo}#{num}', cm.get('body') or '',
                                          is_bot=(cm.get('user') or {}).get('type') == 'Bot',
                                          extra={'comment_url': cm.get('html_url', ''), 'login': login})
                    t['human_reply_at'] = t.get('human_reply_at') or (iso(at) if at and item['cls'] != 'AUTO_REPLY' else None)
                    t['last_inbound_at'] = iso(at) if at else t.get('last_inbound_at')
                    res['gh_new'] += 1
                    res['classes'][item['cls']] = res['classes'].get(item['cls'], 0) + 1
                led.d['inbox']['gh_cursor'][url] = top
            except Exception as e:  # noqa: BLE001 - one issue failing must not hide the others
                res['errors'].append(f'{repo}#{num}: {type(e).__name__}: {str(e)[:120]}')
    except Exception as e:  # noqa: BLE001
        res['errors'].append(f'GitHub: {e}')
    led.d['inbox']['last_run'] = iso(now)
    return res


def gh_api_cli(path: str):
    p = subprocess.run(['gh', 'api', path], capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip()[:200])
    return json.loads(p.stdout or 'null')


def render_inbox(led: Ledger, now: datetime) -> str:
    seen = sorted(led.d['inbox']['seen'].values(), key=lambda x: x.get('at') or '', reverse=True)
    need = [x for x in seen if x['cls'] in NEEDS_HUMAN and not x.get('handled')]
    auto = [x for x in seen if x not in need]
    L = [f'# GRI outreach inbox ({iso(now)})', '',
         'Newest first. A GRANT_CLAIM is only what the sender wrote; it is NOT verified. The job never replies to '
         'GRANT_CLAIM, QUESTION or REFUSAL. Acknowledge an item with `ops/outreach_daily.sh ack <id>` once handled.', '',
         f'## NEEDS AGENT/HUMAN ({len(need)})', '']
    if not need:
        L.append('Nothing waiting.')
    for x in need:
        L += [f'### {x["cls"]}: {x.get("address") or x.get("from")} ({x["at"]})', f'- id `{x["id"]}`, thread `{x["thread"]}`, subject: {x["subject"]}',
              f'- exact words: "{x["quote"]}"' if x['cls'] == 'GRANT_CLAIM' else f'- words: "{x["quote"]}"', '']
    L += ['', f'## Everything seen ({len(seen)})', '', '| when | class | from | subject | handled |', '|---|---|---|---|---|']
    for x in seen[:150]:
        L.append(f'| {x["at"]} | {x["cls"]} | {x.get("address") or x.get("from")} | {x["subject"][:70].replace("|", "/")} | {"yes" if x.get("handled") else "NO"} |')
    sup = led.d['suppressed']
    L += ['', f'## Suppressed addresses ({len(sup)})', '']
    L += [f'- {a}: {v["reason"]} ({v["at"]})' for a, v in sup.items()] or ['None.']
    return '\n'.join(L) + '\n'


# --- contact discovery (read-only, official site only) -----------------------------------------

ROLE_TOKENS = {'info', 'sales', 'sale', 'contact', 'contacts', 'contactus', 'enquiry', 'enquiries', 'inquiry', 'inquiries', 'hello', 'hi',
               'business', 'biz', 'bd', 'bizdev', 'partner', 'partners', 'partnership', 'partnerships', 'cooperation', 'cooperate', 'coop',
               'marketing', 'market', 'service', 'services', 'support', 'export', 'overseas', 'global', 'international', 'intl', 'office',
               'mail', 'press', 'media', 'pr', 'trade', 'order', 'orders', 'customer', 'customers', 'cs', 'team', 'general', 'presales',
               'solutions', 'solution', 'oem', 'commercial', 'cn', 'us', 'eu', 'de', 'uk', 'jp', 'kr', 'asia', 'america', 'europe', 'na',
               'apac', 'emea', 'usa', 'hk', 'fr', 'it', 'es', 'in', 'sg', 'en', 'zh'}
BLOCK_TOKENS = {'noreply', 'norepl', 'donotreply', 'privacy', 'abuse', 'security', 'webmaster', 'postmaster', 'hr', 'jobs', 'job', 'career',
                'careers', 'recruit', 'recruitment', 'legal', 'compliance', 'billing', 'invoice', 'invoices', 'accounting', 'finance', 'gdpr'}
RANK = {'sales': 0, 'sale': 0, 'info': 0, 'contact': 0, 'contacts': 0, 'contactus': 0, 'business': 0, 'biz': 0, 'bd': 0, 'bizdev': 0,
        'partner': 0, 'partners': 0, 'partnership': 0, 'partnerships': 0, 'cooperation': 0, 'cooperate': 0, 'coop': 0, 'presales': 0,
        'enquiry': 1, 'enquiries': 1, 'inquiry': 1, 'inquiries': 1, 'hello': 1, 'hi': 1, 'marketing': 1, 'market': 1, 'export': 1,
        'overseas': 1, 'global': 1, 'international': 1, 'intl': 1, 'office': 1, 'mail': 1, 'trade': 1, 'general': 1, 'commercial': 1,
        'service': 2, 'services': 2, 'support': 2, 'customer': 2, 'customers': 2, 'cs': 2, 'oem': 2, 'order': 2, 'orders': 2,
        'solutions': 2, 'solution': 2, 'team': 2, 'press': 3, 'media': 3, 'pr': 3}


def role_rank(local: str) -> int | None:
    """Rank (0 best) of a role-based local part, None when it is not a business role address (e.g. a person's name)."""
    toks = [t for t in re.split(r'[._\-+\d]+', local.lower()) if t]
    if not toks or any(t in BLOCK_TOKENS for t in toks):
        return None
    if any(t not in ROLE_TOKENS for t in toks):
        return None
    ranks = [RANK[t] for t in toks if t in RANK]
    return min(ranks) if ranks else None


def accept_address(addr: str, site_host: str) -> bool:
    a = norm_addr(addr)
    if not EMAIL_RE.fullmatch(a):
        return False
    local, dom = a.rsplit('@', 1)
    if dom in FREE_MAIL or reg_domain(dom) != reg_domain(site_host):
        return False
    if re.search(r'\.(png|jpe?g|gif|svg|webp|css|js)$', dom) or dom.split('.')[0] in ('example', 'sentry', 'wixpress'):
        return False
    return role_rank(local) is not None


def decode_cf(h: str) -> str:
    try:
        key = int(h[:2], 16)
        return ''.join(chr(int(h[i:i + 2], 16) ^ key) for i in range(2, len(h), 2))
    except ValueError:
        return ''


def extract_emails(page: str) -> list[str]:
    t = page
    for m in re.finditer(r'data-cfemail="([0-9a-fA-F]+)"', t):
        t += ' ' + decode_cf(m.group(1))
    t = htmllib.unescape(t)
    t = re.sub(r'\s*[\[(]\s*at\s*[\])]\s*|＠', '@', t, flags=re.I)
    t = re.sub(r'\s*[\[(]\s*dot\s*[\])]\s*', '.', t, flags=re.I)
    t = urllib.parse.unquote(t) if 'mailto:' in t else t
    return list(dict.fromkeys(m.group(0).lower().strip('.') for m in EMAIL_RE.finditer(t)))


class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self._href, self._txt = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self._href, self._txt = dict(attrs).get('href'), []

    def handle_data(self, data):
        if self._href is not None:
            self._txt.append(data)

    def handle_endtag(self, tag):
        if tag == 'a' and self._href is not None:
            self.links.append((self._href, ''.join(self._txt).strip()))
            self._href = None


LINK_KEYS = [(re.compile(r'contact|lianxi|联系|联络|reach-us|get-in-touch', re.I), 0),
             (re.compile(r'sales|business|partner|cooperat|商务|合作|enquir|inquir|咨询|distribut|dealer|buy', re.I), 1),
             (re.compile(r'about|company|关于|support|service|imprint|impressum', re.I), 2)]


def contact_links(base: str, page: str, limit: int = 5) -> list[str]:
    p = _Links()
    try:
        p.feed(page)
    except Exception:  # noqa: BLE001
        pass
    host = reg_domain(urllib.parse.urlsplit(base).hostname or '')
    scored = {}
    for href, text in p.links:
        if not href or href.startswith(('mailto:', 'javascript:', 'tel:', '#')):
            continue
        u = urllib.parse.urljoin(base, href.split('#')[0])
        sp = urllib.parse.urlsplit(u)
        if sp.scheme not in ('http', 'https') or reg_domain(sp.hostname or '') != host or re.search(r'\.(pdf|jpe?g|png|zip|mp4)$', sp.path, re.I):
            continue
        for rx, score in LINK_KEYS:
            if rx.search(sp.path + ' ' + text):
                scored[u] = min(score, scored.get(u, 9))
                break
    return [u for u, _ in sorted(scored.items(), key=lambda kv: (kv[1], len(kv[0])))][:limit]


class Fetcher:
    """Polite read-only GET: robots.txt honoured, one request per host per second, 15 s timeout, 1.5 MB cap."""

    def __init__(self, pause: float = 1.0):
        self.pause, self.last, self.robots = pause, {}, {}

    def _raw(self, url: str) -> tuple[int, str]:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en,zh;q=0.8', 'Accept': 'text/html,*/*;q=0.5'})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                raw = r.read(1_500_000)
                cs = r.headers.get_content_charset()
                code = r.status
        except urllib.error.HTTPError as e:
            return e.code, ''
        except Exception:  # noqa: BLE001
            return 0, ''
        for enc in ([cs] if cs else []) + ['utf-8', 'gb18030']:
            try:
                return code, raw.decode(enc)
            except (UnicodeDecodeError, LookupError):
                continue
        return code, raw.decode('utf-8', 'replace')

    def allowed(self, url: str) -> bool:
        sp = urllib.parse.urlsplit(url)
        origin = f'{sp.scheme}://{sp.netloc}'
        if origin not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            code, txt = self._raw(origin + '/robots.txt')
            if code == 200 and txt:
                rp.parse(txt.splitlines())
                self.robots[origin] = rp
            else:
                self.robots[origin] = None
        rp = self.robots[origin]
        return True if rp is None else rp.can_fetch(UA, url)

    def get(self, url: str) -> tuple[int, str]:
        if not self.allowed(url):
            return 403, ''
        host = urllib.parse.urlsplit(url).hostname
        wait = self.last.get(host, 0) + self.pause - time.time()
        if wait > 0:
            time.sleep(wait)
        res = self._raw(url)
        self.last[host] = time.time()
        return res


def discover_contact(site: str, fetch) -> dict | None:
    """Business address literally published on the maker's own site. -> {'address','source_url','role'} or None.
    `fetch(url) -> (status, text)`. Nothing is ever guessed or generated: the address string must be on the page."""
    if not site:
        return None
    if not re.match(r'https?://', site):
        site = 'https://' + site
    host = urllib.parse.urlsplit(site).hostname or ''
    pages = [site]
    seen, found = set(), []
    while pages and len(seen) < 5:
        u = pages.pop(0)
        if u in seen:
            continue
        seen.add(u)
        code, txt = fetch(u)
        if code != 200 or not txt:
            continue
        for a in extract_emails(txt):
            if accept_address(a, host) and role_rank(a.split('@')[0]) <= 2:      # press/media/pr desks are the wrong audience
                found.append((role_rank(a.split('@')[0]), 0 if re.search(r'contact|lianxi|联系', u, re.I) else 1, len(found), a, u))
        if len(seen) == 1:
            pages += contact_links(u, txt)
    if not found:
        return None
    best = sorted(found)[0]
    return {'address': best[3], 'source_url': best[4], 'role': best[0]}


def check_provenance(address: str, source_url: str) -> None:
    """Reject any address without a source URL (and obviously unusable ones). Raises ValueError."""
    if not EMAIL_RE.fullmatch(norm_addr(address)):
        raise ValueError(f'not an email address: {address!r}')
    if not re.match(r'https?://[^\s]+\.[^\s]+', source_url or ''):
        raise ValueError(f'no source URL recorded for {address}: refusing to use it')
    if addr_domain(address) in FREE_MAIL:
        raise ValueError(f'free-mail address refused: {address}')


# --- database (read only) ---------------------------------------------------------------------

def load_db() -> dict:
    """Companies, public maker contacts, the site's own maker-invitation records and the pilot list."""
    sys.path.insert(0, str(PIPELINE))
    import gri_common  # noqa: PLC0415
    ra = gri_common.rest_all
    db = {'companies': ra('companies?select=id,slug,name_en,name_zh,short_name,website,website_zh,status,country'),
          'contacts': ra('maker_contacts?select=id,company_id,channel,address,purpose,lang,source_url,verified_at,do_not_contact'),
          'outreach': ra('maker_outreach?select=id,company_id,kind,status,sent_at'),
          'robots': ra('robots?select=slug,name_en,status,company_id&status=eq.published')}
    try:
        r = gri_common.rest('GET', 'app_settings?select=value&key=eq.outreach_pilot', prefer='')
        db['pilot'] = (r[0]['value'] or {}).get('companies', []) if r else []
    except Exception:  # noqa: BLE001
        db['pilot'] = []
    return db


class CompanyIndex:
    def __init__(self, db: dict):
        self.by_key: dict[str, list] = {}
        for c in db.get('companies', []):
            for k in ('name_en', 'short_name', 'name_zh', 'slug'):
                if c.get(k):
                    self.by_key.setdefault(nname(c[k]), []).append(c)
        self.contacts: dict[str, list] = {}
        for ct in db.get('contacts', []):
            self.contacts.setdefault(ct['company_id'], []).append(ct)
        self.outreach_companies = {o['company_id'] for o in db.get('outreach', [])}
        self.pilot = set(db.get('pilot', []))
        self.by_id = {c['id']: c for c in db.get('companies', [])}

    def find(self, manufacturer: str) -> dict | None:
        r = self.by_key.get(nname(manufacturer))
        if not r:
            return None
        pub = [c for c in r if c.get('status') == 'published']
        return (pub or r)[0]


LEGAL_SUFFIX = re.compile(r'[,\s]+(co\.?,?\s*ltd\.?|co\.?,?\s*limited|inc\.?|corp\.?|corporation|gmbh|ltd\.?|limited|llc|s\.?a\.?)\s*$', re.I)


def display_name(company: dict, manufacturer: str) -> str:
    n = company.get('short_name') or company.get('name_en') or manufacturer
    n = htmllib.unescape(n).replace('\xa0', ' ')
    prev = None
    while prev != n:
        prev, n = n, LEGAL_SUFFIX.sub('', n).strip(' ,')
    return n or manufacturer


# --- HighLevel dedupe and guard ---------------------------------------------------------------

def hl_recent_contact(hl: HL, address: str, now: datetime, days: int) -> str:
    """Reason string when HighLevel shows ANY conversation with this address or its domain in the last `days` days
    (any campaign, either direction); '' when none. Raises HLError when HighLevel cannot be asked."""
    a, dom = norm_addr(address), reg_domain(addr_domain(address))
    cutoff = now - timedelta(days=days)
    for q in (a, dom):
        for c in hl.search(q):
            ce = norm_addr(c.get('email'))
            if ce != a and reg_domain(addr_domain(ce)) != dom:
                continue
            last = parse_dt(c.get('lastMessageDate'))
            if last and last >= cutoff:
                return f'HighLevel conversation with {ce} on {last:%Y-%m-%d} (tags {",".join((c.get("tags") or [])[:3])})'
    return ''


def name_match(a: str, b: str) -> bool:
    a, b = nname(a), nname(b)
    return bool(a and b) and (a == b or (min(len(a), len(b)) >= 5 and (a in b or b in a)))


def hl_company_contact(hl: HL, names: list[str], now: datetime, days: int, recent: list[dict] | None = None) -> str:
    """Reason when a HighLevel conversation of the last `days` days belongs to a contact whose company name is this maker
    (catches the same company reached at another domain, e.g. contact@eliterobots.com vs service@elibot.com)."""
    cutoff = now - timedelta(days=days)
    rows = list(recent or [])
    for n in names[:2]:
        if n:
            rows += hl.search(n)
    for c in rows:
        last = parse_dt(c.get('lastMessageDate'))
        if not last or last < cutoff:
            continue
        for theirs in (c.get('companyName'), c.get('contactName')):
            if theirs and any(name_match(theirs, n) for n in names):
                return f'HighLevel conversation with company "{theirs}" ({c.get("email")}) on {last:%Y-%m-%d}'
    return ''


def hl_outbound_stats(hl: HL, now: datetime) -> dict:
    """Outbound email from julien@ in the last 24 h and 3 days over ALL campaigns, and how many 3-day sends failed or bounced."""
    out = {'out_24h': 0, 'out_3d': 0, 'bad_3d': 0}
    for c in hl.conversations(now - timedelta(days=3)):
        if newsletter_only(c.get('tags')):
            continue
        for m in hl.messages(c['id']):
            at = parse_dt(m.get('dateAdded'))
            if not at or at < now - timedelta(days=3) or msg_direction(m) != 'outbound' or (m.get('messageType') or 'TYPE_EMAIL') != 'TYPE_EMAIL':
                continue
            ids = msg_email_ids(m)
            em = hl.email(ids[0]) if ids else {}
            frm = (em.get('from') or '').lower()
            if em and SENDER not in frm:
                continue
            if not em and SENDER not in json.dumps(c.get('lastChannelAccount') or []).lower():
                continue
            out['out_3d'] += 1
            if at >= now - timedelta(hours=24):
                out['out_24h'] += 1
            if (em.get('status') or '').lower() in ('failed', 'bounced', 'undelivered', 'rejected', 'error'):
                out['bad_3d'] += 1
    return out


# --- stage B: plan ----------------------------------------------------------------------------

def pending_pool(facts: Facts) -> list[dict]:
    sweep = facts.reg.get('sweep') or {}
    pool = []
    for m in sweep.get('manufacturers', []):
        pend = []
        for pl in m.get('pending_listings', []):
            row = facts.listings.get(pl['slug'])
            if not row or row['status'] != 'source_audit_pending' or pl.get('excluded_hold') or row.get('outreach'):
                continue
            pend.append({'slug': pl['slug'], 'name': pl.get('name') or row['name'], 'category': pl.get('category', '')})
        if pend:
            pool.append({'manufacturer': m['manufacturer'], 'pending': sorted(pend, key=lambda x: x['name'].lower())})
    pool.sort(key=lambda p: (-len(p['pending']), p['manufacturer']))
    return pool


NEVER_CONTACT = {nname(x) for x in ('DJI', 'Orbbec', 'dexh13')}


def make_spec(kind: str, maker: str, company: dict, listings: list[dict], address: str, facts_held: dict | None, total: int,
              source_url: str = '') -> dict:
    """Spec for ops/outreach_email.py (HTML email). kind: generic | specific."""
    zh_name = (company.get('name_zh') or '').strip()
    zh = bool(zh_name) and (company.get('country') or '') in ('CN', 'HK', 'MO')
    slug = company['slug']
    shown = listings[:5]
    names = ', '.join(l['name'] for l in shown[:3])
    spec = {'slug': slug, 'channel': 'email', 'maker': maker, 'company': maker, 'to': address, 'unsubscribe': True, 'source': [],
            'listings': [{'label': l['name'], 'url': f'{SITE}/en/robots/{l["slug"]}'} for l in shown]}
    if kind == 'specific' and facts_held:
        h = facts_held
        pin12 = h['pin'][:12]
        spec['source'] = [f'{h["repo"]} @ {h["pin"]}'] + ([h['path']] if h['path'] else [])
        spec['listings'] = [{'label': h['name'] + ' on Global Robot Index', 'url': f'{SITE}/en/robots/{h["slug"]}'}]
        spec['product'] = h['name']
        spec['facts'] = [f'Our review of this source says: "{h["blocker"]}"']
        if h['class'] == 'licence':
            spec['subject'] = f'Licence for {h["name"]}: {h["repo"].split("/")[1]} @ {pin12} — Global Robot Index'
            spec['question'] = f'Under which terms may we convert and publish the model files in {h["repo"]} @ {pin12}, with attribution to {maker}?'
            spec['options'] = ['A) Yes, under this licence: ___ (a line such as "free to reuse with attribution" or a LICENSE file is enough)',
                               'B) No', 'C) Please contact someone else']
        else:
            spec['subject'] = f'Which model file is the {h["name"]}? {h["repo"].split("/")[1]} @ {pin12} — Global Robot Index'
            spec['question'] = f'Is `{h["path"] or h["repo"]}` ({h["repo"]} @ {pin12}) the official model of the {h["name"]}, or is there a different official file?'
            spec['options'] = ['A) Yes, that file is the right one (and the licence is: ___)', 'B) No, the right file or link is: ___',
                               'C) Please contact someone else']
        if zh:
            spec['zh'] = {'maker': zh_name, 'product': h['name'],
                          'facts': [f'我们对该来源的评审结论（英文原文）："{h["blocker"]}"'],
                          'question': f'我们能否在署名 {zh_name} 的前提下转换并发布 {h["repo"]} @ {pin12} 中的模型文件？请说明适用的条款。' if h['class'] == 'licence'
                          else f'`{h["path"] or h["repo"]}`（{h["repo"]} @ {pin12}）是否就是 {h["name"]} 的官方模型？若不是，请告知正确的官方文件。',
                          'options': ['A) 是/可以，条款：___', 'B) 不可以', 'C) 请联系其他同事']}
            spec['subject'] += ' / 3D 模型许可'
        return spec
    spec['subject'] = f'Official 3D files for {maker} robots — Global Robot Index'
    more = f' (and {total - len(shown)} more listed)' if total > len(shown) else ''
    spec['product'] = f'{maker}: {names}{more}'
    spec['question'] = 'Is there an official 3D, STEP or URDF file of these robots that we may publish, and under which licence?'
    spec['options'] = ['A) Yes: here is the official file or link and its licence: ___', 'B) No, these files are not shared',
                       'C) Please contact someone else: ___']
    if zh:
        spec['subject'] += ' / 官方 3D 文件'
        spec['zh'] = {'maker': zh_name, 'product': f'{zh_name}：{names}' + (f'（另有 {total - len(shown)} 款）' if total > len(shown) else ''),
                      'question': '贵司是否有可由我们发布的官方 3D、STEP 或 URDF 文件？适用什么许可证？',
                      'options': ['A) 有：官方文件或链接及其许可证：___', 'B) 没有，这些文件不对外提供', 'C) 请联系其他同事：___']}
    return spec


def render_followup(thread: dict) -> str:
    """Short follow-up HTML: same question, links to up to 3 listings, unsubscribe line."""
    s_en = oe.STRINGS['en']
    maker = thread['maker']
    sent = (parse_dt(thread['first_at']) or utcnow()).strftime('%-d %B')
    links = ' · '.join(f'<a href="{htmllib.escape(oe.utm_url(u, thread["slug"], "email"), quote=True)}" style="{oe.LINK}">{htmllib.escape(n)}</a>'
                       for n, u in thread['listings'][:3])
    zh = thread.get('zh')
    P = oe.P
    parts = [f'<p style="{P}">{htmllib.escape(s_en["greeting"].format(maker=maker))}</p>',
             f'<p style="{P}">A short follow-up to my email of {sent}, in case it got lost: we would like to show {links} as free 3D models '
             f'on Global Robot Index, credited to {htmllib.escape(maker)} and the original licence, if you have an official file we may publish.</p>',
             f'<p style="margin:0 0 12px;font:bold 17px/1.5 {oe.FONT};color:#111">{htmllib.escape(thread["question"])}</p>',
             oe._options(thread['options']),
             f'<p style="{P}">{htmllib.escape(s_en["forward"])}</p>',
             f'<p style="margin:0 0 16px;font:14px/1.5 {oe.FONT};color:#555">{htmllib.escape(s_en["unsubscribe"])}</p>']
    if zh:
        z = oe.STRINGS['zh']
        parts += ['<hr style="border:0;border-top:1px solid #d9dce1;margin:32px 0">',
                  f'<p style="{P}">{htmllib.escape(z["greeting"].format(maker=zh["maker"]))}</p>',
                  f'<p style="{P}">这是对我 {sent} 邮件的简短跟进，以防邮件遗漏：若贵司有可由我们发布的官方文件，我们希望把 {links} 作为免费 3D 模型展示在 Global Robot Index，并注明 {htmllib.escape(zh["maker"])} 的署名和原始许可证。</p>',
                  f'<p style="margin:0 0 12px;font:bold 17px/1.5 {oe.FONT};color:#111">{htmllib.escape(zh["question"])}</p>',
                  oe._options(zh['options']),
                  f'<p style="margin:0 0 16px;font:14px/1.5 {oe.FONT};color:#555">{htmllib.escape(z["unsubscribe"])}</p>']
    parts.append(f'<p style="margin:0;font:16px/1.6 {oe.FONT};color:#111">{s_en["thanks"]}<br>Julien Gadea<br>Global Robot Index<br>'
                 f'<a href="{htmllib.escape(oe.utm_url(SITE, thread["slug"], "email"), quote=True)}" style="{oe.LINK}">globalrobotindex.com</a></p>')
    return f'<div style="max-width:600px;margin:0 auto;padding:8px 4px;font:16px/1.6 {oe.FONT};color:#111">{"".join(parts)}</div>\n'


def candidate_address(c: dict, company: dict, ci: CompanyIndex, cache: dict, fetch, cfg: dict, now: datetime) -> tuple[dict | None, str]:
    """-> ({'address','source_url','origin'}, '') or (None, reason). Database contacts first, then the official site."""
    for ct in ci.contacts.get(company['id'], []):
        if ct['channel'] == 'email' and not ct.get('do_not_contact') and ct.get('source_url'):
            try:
                check_provenance(ct['address'], ct['source_url'])
            except ValueError:
                continue
            if re.search(r'press|media|public relations', (ct.get('purpose') or '').lower()) or role_rank(norm_addr(ct['address']).split('@')[0]) == 3:
                continue
            return {'address': norm_addr(ct['address']), 'source_url': ct['source_url'], 'origin': 'database maker_contacts'}, ''
    key = company['slug']
    hit = cache.get(key)
    if hit and (parse_dt(hit['checked_at']) or now) > now - timedelta(days=cfg['lookup_retry_days']):
        if hit.get('address') and (role_rank(hit['address'].split('@')[0]) or 0) > 2:
            return None, 'cached address is a press desk'
        if hit.get('address'):
            return {**{k: hit[k] for k in ('address', 'source_url')}, 'origin': 'official site (cached)'}, ''
        return None, 'no public business address found (cached lookup)'
    for site in (company.get('website'), company.get('website_zh')):
        if not site:
            continue
        r = discover_contact(site, fetch)
        if r:
            cache[key] = {'checked_at': iso(now), 'address': r['address'], 'source_url': r['source_url'], 'site': site}
            return {'address': r['address'], 'source_url': r['source_url'], 'origin': 'official site'}, ''
    cache[key] = {'checked_at': iso(now), 'address': None, 'site': company.get('website')}
    return None, 'no public business address on the official site'


def stage_plan(led: Ledger, hl: HL | None, facts: Facts, db: dict, cfg: dict, now: datetime, fetch, cache: dict,
               outbox: Path, render=True) -> dict:
    """Choose today's NEW makers (hard cap) and due follow-ups. Writes rendered emails below `outbox`. Sends nothing."""
    plan = {'date': now.astimezone().strftime('%Y-%m-%d'), 'new': [], 'followups': [], 'skipped': {}, 'examined': 0, 'errors': [],
            'cap_new': 0, 'cap_followups': 0}
    skipped = plan['skipped']

    def skip(reason):
        skipped[reason] = skipped.get(reason, 0) + 1

    ci = CompanyIndex(db)
    today = plan['date']
    already_new = sum(1 for s in led.d['sends'] if s.get('ok', True) and s.get('kind') == 'new' and s.get('day') == today)
    already_fu = sum(1 for s in led.d['sends'] if s.get('ok', True) and s.get('kind') == 'followup' and s.get('day') == today)
    plan['cap_new'] = max(0, min(cfg['new_per_day'], HARD_NEW) - already_new)
    plan['cap_followups'] = max(0, min(cfg['followups_per_day'], HARD_FOLLOWUPS) - already_fu)
    out_dir = outbox / today
    n = 0

    # follow-ups first (they are replies to people who already know us)
    for th in due_followups(led, facts, cfg, now):
        if len(plan['followups']) >= plan['cap_followups']:
            break
        why = send_blockers(led, th['address'], cfg, now, followup=True)
        if why:
            skip('followup: ' + why)
            continue
        subj = th['subject'] if th['subject'].lower().startswith('re:') else 'Re: ' + th['subject']
        n += 1
        html_path = out_dir / f'{n:02d}-followup-{th["slug"]}.html'
        if render:
            write_atomic(html_path, render_followup(th))
        plan['followups'].append({'kind': 'followup', 'maker': th['maker'], 'manufacturer': th['manufacturer'], 'company_slug': th['slug'], 'address': th['address'],
                                  'source_url': th.get('source_url', ''), 'subject': subj, 'html_file': str(html_path), 'ask': th.get('ask', ''),
                                  'listings': [x[1].rsplit('/', 1)[-1] for x in th['listings'][:3]]})

    # 1. cheap, offline filters in rank order
    cands = []
    for p in pending_pool(facts):
        man = p['manufacturer']
        plan['examined'] += 1
        if nname(man) in NEVER_CONTACT:
            skip('standing hold / not to be contacted')
            continue
        company = ci.find(man)
        if not company:
            skip('maker not found in the GRI database')
            continue
        if nname(company.get('name_en')) in NEVER_CONTACT or nname(company.get('short_name')) in NEVER_CONTACT:
            skip('standing hold / not to be contacted')
            continue
        why = facts.maker_contacted(man, company)
        if why:
            skip(why)
            continue
        if led.d['makers'].get(company['slug']):
            skip('already handled by this job')
            continue
        if company['id'] in ci.outreach_companies or company['slug'] in ci.pilot:
            skip("covered by the site's own maker-invitation campaign")
            continue
        if len(cands) >= cfg['max_lookups']:
            skip('lookup budget of this run used up')
            continue
        cands.append((p, company))

    recent_convs = []
    if hl is not None:
        try:
            recent_convs = hl.conversations(now - timedelta(days=cfg['dedupe_days']))
        except HLError as e:
            plan['errors'].append(f'could not list recent HighLevel conversations: {e}')

    # 2. addresses are looked up in small concurrent waves (different hosts), then judged one by one in rank order
    planned_domains = set()
    stop = False
    wave = max(8, 2 * plan['cap_new'])
    for w0 in range(0, len(cands), wave):
        if stop or len(plan['new']) >= plan['cap_new']:
            break
        chunk = cands[w0:w0 + wave]
        with ThreadPoolExecutor(max_workers=8) as ex:
            found = list(ex.map(lambda pc: candidate_address(pc[0], pc[1], ci, cache, fetch, cfg, now), chunk))
        for (p, company), (cand, why) in zip(chunk, found):
            if len(plan['new']) >= plan['cap_new']:
                break
            man = p['manufacturer']
            if not cand:
                skip(why)
                continue
            addr = cand['address']
            try:
                check_provenance(addr, cand['source_url'])
            except ValueError as e:
                skip('address provenance: ' + str(e)[:60])
                continue
            why = send_blockers(led, addr, cfg, now, followup=False)
            if why:
                skip(why)
                continue
            dom = reg_domain(addr_domain(addr))
            if addr in facts.addresses or dom in facts.domains:
                skip('address/domain already in registry')
                continue
            if dom in planned_domains:
                skip('same domain already planned today')
                continue
            if hl is None:
                skip('HighLevel unavailable (skipped to be safe)')
                continue
            try:
                why = hl_recent_contact(hl, addr, now, cfg['dedupe_days']) or hl_company_contact(
                    hl, [display_name(company, man), company.get('name_en') or '', company.get('short_name') or '', man], now,
                    cfg['dedupe_days'], recent_convs)
            except HLError as e:
                if e.code == 429:
                    plan['errors'].append('HighLevel 429 during duplicate check: planning stopped')
                    stop = True
                    break
                skip('HighLevel duplicate check failed (skipped to be safe)')
                continue
            if why:
                skip('contacted by another campaign in the last 21 days')
                continue
            held = [l for l in facts.listings.values() if l['manufacturer'] == man and l['status'] in HELD_ALL]
            hf = held_facts(held)
            name = display_name(company, man)
            spec = make_spec('specific' if hf else 'generic', name, company, p['pending'], addr, hf, len(p['pending']), cand['source_url'])
            n += 1
            planned_domains.add(dom)
            html_path = out_dir / f'{n:02d}-{company["slug"]}.html'
            if render:
                write_atomic(html_path, oe.render_html(spec))
                write_atomic(out_dir / f'{n:02d}-{company["slug"]}.json', json.dumps(spec, indent=1, ensure_ascii=False) + '\n')
            plan['new'].append({'kind': 'new', 'maker': name, 'manufacturer': man, 'company_slug': company['slug'], 'address': addr,
                                'source_url': cand['source_url'], 'origin': cand['origin'], 'subject': spec['subject'], 'html_file': str(html_path),
                                'ask': 'specific' if hf else 'generic', 'pending_count': len(p['pending']),
                                'listings': [l['slug'] for l in p['pending'][:5]], 'lang': 'en+zh' if spec.get('zh') else 'en',
                                'blocker': hf['blocker'] if hf else '', 'held_source': f'{hf["repo"]}@{hf["pin"]}' if hf else ''})
    return plan


def send_blockers(led: Ledger, address: str, cfg: dict, now: datetime, followup: bool) -> str:
    """Reason why this address must not be emailed now ('' = free). Applies to new makers and follow-ups alike."""
    r = led.is_suppressed(address)
    if r:
        return f'suppressed ({r})'
    r = led.do_not_auto(address)
    if r:
        return f'do-not-auto thread: {r[:60]}'
    ts = [parse_dt(s['at']) for s in led.sends_to(address)]
    if any(t and t > now - timedelta(hours=24) for t in ts):
        return 'emailed in the last 24 h'
    last, cls = led.last_inbound(address)
    if last and last > now - timedelta(days=cfg['reply_lock_days']):
        return f'inbound reply in the last {cfg["reply_lock_days"]} days ({cls})'
    if len(ts) >= cfg['max_emails_per_maker']:
        return 'maker already had the maximum number of emails'
    return ''


def threads_from(led: Ledger, facts: Facts, cfg: dict) -> list[dict]:
    """Every email thread we could follow up: the job's own first emails, plus (opt-in) the legacy 3/8 Dec emails."""
    out = []
    for slug, m in led.d['makers'].items():
        sends = [s for s in led.d['sends'] if s.get('maker') == slug and s.get('ok', True)]
        if not sends:
            continue
        out.append({**m, 'slug': slug, 'count': len(sends), 'last_at': max(s['at'] for s in sends), 'first_at': min(s['at'] for s in sends),
                    'legacy': False})
    if cfg.get('followup_legacy'):
        for addr, rows in facts.addresses.items():
            have = {slug for slug, m in led.d['makers'].items() if m.get('address') == addr}
            if have or led.sends_to(addr) or len(rows) != 1 or not rows[0].get('subject') or not rows[0].get('slugs'):
                continue
            r = rows[0]
            ls = [facts.listings[s] for s in r['slugs'] if s in facts.listings]
            if not ls:
                continue
            out.append({'slug': nname(r['maker'])[:30] or addr, 'maker': r['maker'], 'manufacturer': ls[0]['manufacturer'], 'address': addr,
                        'subject': r['subject'], 'count': 1, 'last_at': r['at'], 'first_at': r['at'], 'legacy': True,
                        'listings': [(l['name'], f'{SITE}/en/robots/{l["slug"]}') for l in ls[:3]],
                        'question': 'Is there an official 3D, STEP or URDF file of these robots that we may publish, and under which licence?',
                        'options': ['A) Yes: here is the official file or link and its licence: ___', 'B) No', 'C) Please contact someone else: ___'],
                        'source_url': '', 'ask': 'legacy generic'})
    return out


def due_followups(led: Ledger, facts: Facts, cfg: dict, now: datetime) -> list[dict]:
    """Exactly one email so far, >= 7 days old, no reply of any kind but an automatic one, nothing suppressed."""
    due = []
    for th in threads_from(led, facts, cfg):
        if th['count'] != 1:
            continue
        last = parse_dt(th['last_at'])
        if not last or last > now - timedelta(days=cfg['followup_days']):
            continue
        at, cls = led.last_inbound(th['address'])
        if at and at > last and cls != 'AUTO_REPLY':
            continue
        due.append(th)
    return sorted(due, key=lambda t: t['last_at'])


# --- stage C: send ----------------------------------------------------------------------------

def ghl_send(address: str, subject: str, html_file: str, company: str) -> tuple[bool, str, int]:
    """Run ghl_mail.py (the only allowed email path). -> (ok, highlevel id or error text, exit code)."""
    cmd = [sys.executable, str(GHL_MAIL), '--to', address, '--subject', subject, '--html-file', html_file, '--company', company]
    for t in SUBJECT_TAGS:
        cmd += ['--tag', t]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    out = ((p.stdout or '') + (p.stderr or '')).strip()
    m = re.search(r'^sent (\S+)', out, re.M)
    if p.returncode == 0 and m:
        return True, 'highlevel:' + m.group(1), 0
    return False, out[-300:], p.returncode


def stage_send(led: Ledger, hl: HL, plan: dict, cfg: dict, now_fn, home: Path, sender=ghl_send, sleep=time.sleep, rng=random,
               live: bool | None = None, dry: bool = False, tz=None, persist=lambda: None) -> dict:
    """Send the planned batch if every condition holds. Returns {'sent': [...], 'stopped': reason, 'skipped': reason}."""
    res = {'sent': [], 'stopped': '', 'skipped': ''}
    batch = list(plan['followups']) + list(plan['new'])
    if not batch:
        res['skipped'] = 'nothing planned'
        return res
    now = now_fn()
    try:
        st = hl_outbound_stats(hl, now)
        res['guard'] = st
    except HLError as e:
        st = None
        res['guard_error'] = str(e)
    if dry:
        res['skipped'] = 'dry run'
        return res
    if not (is_live(home) if live is None else live):
        res['skipped'] = 'LIVE flag absent: planned batch written, nothing sent'
        return res
    if paused(home):
        res['skipped'] = 'PAUSE file present'
        return res
    ok, why = in_send_window(now, cfg, tz)
    if not ok:
        res['skipped'] = f'outside sending window: {why}'
        return res
    if st is None:
        res['skipped'] = f'could not read HighLevel outbound counts ({res["guard_error"]}); not sending'
        return res
    if st['out_24h'] >= cfg['global_outbound_24h']:
        res['skipped'] = f'global guard: {st["out_24h"]} outbound emails from {SENDER} in 24 h (limit {cfg["global_outbound_24h"]}, any campaign)'
        return res
    if st['out_3d'] and st['bad_3d'] / st['out_3d'] > cfg['bounce_rate_max']:
        res['skipped'] = f'bounce guard: {st["bad_3d"]} of {st["out_3d"]} sends in 3 days failed/bounced'
        return res
    ledger_bounces = sum(1 for x in led.d['inbox']['seen'].values() if x['cls'] == 'BOUNCE' and (parse_dt(x['at']) or now) > now - timedelta(days=3))
    s3 = [s for s in led.d['sends'] if s.get('ok', True) and (parse_dt(s['at']) or now) > now - timedelta(days=3)]
    if s3 and ledger_bounces / len(s3) > cfg['bounce_rate_max']:
        res['skipped'] = f'bounce guard: {ledger_bounces} bounces for {len(s3)} sends in 3 days'
        return res
    room = cfg['global_outbound_24h'] - st['out_24h']
    batch = batch[:max(0, room)]
    for i, item in enumerate(batch):
        if paused(home):
            res['stopped'] = 'PAUSE appeared during the batch'
            break
        if i:
            sleep(rng.uniform(cfg['pause_min'], cfg['pause_max']))
            if paused(home):
                res['stopped'] = 'PAUSE appeared during the batch'
                break
        now = now_fn()
        okw, whyw = in_send_window(now, cfg, tz)
        if not okw:
            res['stopped'] = f'sending window closed: {whyw}'
            break
        why = send_blockers(led, item['address'], cfg, now, item['kind'] == 'followup')
        if why:
            res.setdefault('refused', []).append({'address': item['address'], 'why': why})
            continue
        if item['kind'] == 'new':
            try:
                check_provenance(item['address'], item.get('source_url', ''))
            except ValueError as e:
                res.setdefault('refused', []).append({'address': item['address'], 'why': str(e)})
                continue
        okk, info, code = sender(item['address'], item['subject'], item['html_file'], item['maker'])
        rec = {'at': iso(now_fn()), 'day': now.astimezone().strftime('%Y-%m-%d'), 'address': item['address'], 'maker': item['company_slug'],
               'kind': item['kind'], 'subject': item['subject'], 'ok': okk, 'highlevel': info if okk else '', 'html_file': item['html_file'],
               'source_url': item.get('source_url', ''), 'listings': item.get('listings', [])}
        if not okk:
            rec['error'] = info
        led.record_send(rec)
        if okk:
            m = led.d['makers'].setdefault(item['company_slug'], {})
            if item['kind'] == 'new':
                m.update({'manufacturer': item['manufacturer'], 'maker': item['maker'], 'address': item['address'], 'source_url': item['source_url'],
                          'subject': item['subject'], 'ask': item['ask'], 'listings': [(l, f'{SITE}/en/robots/{l}') for l in item['listings']][:3],
                          'question': '', 'options': []})
                spec = read_json(Path(item['html_file']).with_suffix('.json'), {}) or {}
                m['question'] = spec.get('question', '')
                m['options'] = spec.get('options', [])
                if spec.get('zh'):
                    m['zh'] = {'maker': spec['zh'].get('maker', ''), 'question': spec['zh'].get('question', ''), 'options': spec['zh'].get('options', [])}
                m['listings'] = [(next((x['name'] for x in spec.get('listings', []) if x['url'].endswith('/' + l)), l), f'{SITE}/en/robots/{l}') for l in item['listings']][:3]
            res['sent'].append({'address': item['address'], 'id': info, 'kind': item['kind']})
        else:
            if code == 2:
                led.suppress(item['address'], 'HighLevel refused (unsubscribed/bounced/invalid)', 'ghl_mail exit 2')
            res['stopped'] = f'send error ({"HTTP 429" if "429" in info else "error"}): {info[:160]}'
        persist()                       # the ledger is saved after every email, so a crash can never forget one
        if res['stopped']:
            break
    return res


def stage_bumps(led: Ledger, cfg: dict, now: datetime, gh_comment=None, gh=None) -> list[dict]:
    """At most one bump comment per GitHub thread, only after 14 days of silence, only on open issues with no
    reply from anyone but us."""
    gh_comment = gh_comment or gh_comment_cli
    done = []
    for url, t in sorted(led.d['threads'].items()):
        if len(done) >= cfg['github_bumps_per_day']:
            break
        if t.get('bumped_at') or t.get('state') != 'open' or t.get('human_reply_at') or t.get('last_inbound_at'):
            continue
        posted = parse_dt(t.get('posted'))
        if not posted or posted > now - timedelta(days=cfg['issue_bump_days']):
            continue
        body = ('Gentle reminder, no rush: we asked above whether the files in this repository may be published as free 3D models '
                'on Global Robot Index (credited to the maker, original licence shown). A one-line answer is enough: '
                'A) yes, under this licence: ___, B) no, C) please ask someone else. If you would rather not be asked again, '
                'reply STOP and we will not write again.')
        gh_comment(t['repo'], t['number'], body)
        t['bumped_at'] = iso(now)
        done.append({'issue': url})
    return done


def gh_comment_cli(repo: str, number: int, body: str) -> None:
    p = subprocess.run(['gh', 'issue', 'comment', str(number), '--repo', repo, '--body', body], capture_output=True, text=True, timeout=60)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout).strip()[:200])


# --- registry record --------------------------------------------------------------------------

def registry_record(led: Ledger, now: datetime) -> dict:
    return {'date': '2026-12-10', 'generated': iso(now), 'campaign': oe.CAMPAIGN,
            'note': 'Written by ops/outreach_daily.py; one row per email sent by the daily job. Do not edit by hand.',
            'sends': [s for s in led.d['sends'] if s.get('ok', True)],
            'suppressed': led.d['suppressed'], 'github_bumps': {u: t['bumped_at'] for u, t in led.d['threads'].items() if t.get('bumped_at')}}


def publish_registry(led: Ledger, now: datetime, log_=None) -> str:
    """Scoped commit + fast-forward push of the registry record from the job's own worktree. Never forces."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from nightly_git import Blocked, commit_scoped, prepare_worktree, safe_push  # noqa: PLC0415
    try:
        prepare_worktree(ROOT, REL_WT)
        write_json(REL_WT / REGISTRY_OUT, registry_record(led, now))
        sha = commit_scoped(REL_WT, [REGISTRY_OUT], f'Outreach daily record {now:%Y-%m-%d}: {len([s for s in led.d["sends"] if s.get("ok", True)])} sends in total')
        if not sha:
            return 'registry record unchanged'
        safe_push(REL_WT)
        return f'registry record pushed ({sha[:8]})'
    except Blocked as b:
        return f'registry record NOT pushed: {b.reason}'
    except Exception as e:  # noqa: BLE001
        return f'registry record NOT pushed: {type(e).__name__}: {str(e)[:160]}'


# --- stage D: watch ---------------------------------------------------------------------------

PERMISSIVE = {'mit', 'apache-2.0', 'bsd-2-clause', 'bsd-3-clause', 'bsd-3-clause-clear', 'isc', 'cc-by-4.0', 'cc0-1.0', 'unlicense', 'zlib', '0bsd', 'cc-by-3.0'}
GEOM_EXT = ('.urdf', '.xacro', '.mjcf', '.step', '.stp', '.stl', '.dae', '.obj', '.usd', '.usda', '.glb')
LICENSE_NAMES = re.compile(r'^(licen[cs]e|notice|copying|copyright)(\.|$|-|_)', re.I)
EXTRA_WATCH = ['RealManRobot/Dev_Center', 'Dobot-Arm/dobot_atom_ros2', 'LejuRobotics/kuavo-ros-opensource', 'neuromeka-robotics/moby-ros2',
               'zsibot/genisom_model', 'PetoiCamp/ros_opencat', 'FAIR-INNOVATION/frcobot_ros2', 'AuboRobot/aubo_description', 'JakaCobot/jaka_ros2',
               'FFTAI/Wiki-GRx-Models', 'Kawasaki-Robotics/khi_robot', 'RokaeRobot/rokae_ros2', 'linker-bot/linkerhand-urdf',
               'engineai-robotics/engineai_robotics_description', 'userguide-galaxea/robot_descriptions', 'pollen-robotics/reachy_mini',
               'orbbec/OrbbecSDK_ROS2', 'HebiRobotics/hebi-cad', 'SafeRoboticsLab/GhostSDK']


def watch_repos(facts: Facts) -> dict[str, dict]:
    """repo -> {'pin': recorded pin or '', 'slugs': [...]} for every held source repo in the registry, plus the named maker repos."""
    repos: dict[str, dict] = {}
    for l in facts.listings.values():
        if l['status'] not in HELD_ALL + ('existing_permission_or_identity_request', 'held_asset_licence'):
            continue
        src = parse_source(l.get('source'))
        if src:
            e = repos.setdefault(src[0], {'pin': src[1], 'slugs': []})
            e['slugs'].append(l['slug'])
    for iss in facts.issues.values():
        repos.setdefault(iss['repo'], {'pin': '', 'slugs': []})
    for r in EXTRA_WATCH:
        repos.setdefault(r, {'pin': '', 'slugs': []})
    return repos


def repo_state(repo: str, gh) -> dict:
    info = gh(f'repos/{repo}')
    branch = info.get('default_branch') or 'main'
    head = (gh(f'repos/{repo}/commits/{urllib.parse.quote(branch)}') or {}).get('sha', '')
    root = gh(f'repos/{repo}/contents') or []
    files = sorted(f['name'] for f in root if f.get('type') == 'file' and LICENSE_NAMES.match(f['name']))
    spdx = ((info.get('license') or {}).get('spdx_id') or '')
    return {'default_branch': branch, 'head': head, 'license_files': files, 'spdx': spdx, 'pushed_at': info.get('pushed_at', ''),
            'archived': bool(info.get('archived')), 'checked_at': ''}


def stage_watch_licences(led: Ledger, facts: Facts, now: datetime, gh=None, budget: int = 60) -> dict:
    gh = gh or gh_api_cli
    res = {'checked': 0, 'changes': [], 'errors': [], 'baseline': 0}
    store = led.d['watch']['repos']
    for repo, meta in sorted(watch_repos(facts).items()):
        if res['checked'] >= budget:
            break
        try:
            st = repo_state(repo, gh)
        except Exception as e:  # noqa: BLE001
            res['errors'].append(f'{repo}: {str(e)[:100]}')
            continue
        res['checked'] += 1
        st['checked_at'] = iso(now)
        old = store.get(repo)
        st['pin'] = meta['pin']
        if old is None:
            res['baseline'] += 1
        else:
            if set(st['license_files']) - set(old.get('license_files', [])):
                res['changes'].append({'repo': repo, 'what': 'LICENSE/NOTICE file added', 'files': st['license_files'], 'spdx': st['spdx'],
                                       'pin': meta['pin'], 'slugs': meta['slugs']})
            if st['head'] and old.get('head') and st['head'] != old['head']:
                res['changes'].append({'repo': repo, 'what': 'default branch moved', 'from': old['head'][:12], 'to': st['head'][:12],
                                       'pin': meta['pin'], 'slugs': meta['slugs']})
            if st['spdx'] and st['spdx'] != old.get('spdx'):
                res['changes'].append({'repo': repo, 'what': f'licence detected: {old.get("spdx") or "none"} -> {st["spdx"]}', 'pin': meta['pin'], 'slugs': meta['slugs']})
        store[repo] = st
    led.d['watch']['licences_at'] = iso(now)
    return res


def stage_watch_listings(led: Ledger, db: dict, facts: Facts, now: datetime, gh=None, max_makers: int = 5) -> dict:
    """Published GRI listings that are not in the coverage queue; bounded GitHub check of their makers. Flags only."""
    gh = gh or gh_api_cli
    res = {'new_listings': [], 'new_manufacturers': {}, 'checked': [], 'flagged': [], 'errors': []}
    ci = CompanyIndex(db)
    for r in db.get('robots', []):
        if r['slug'] in facts.listings:
            continue
        c = ci.by_id.get(r['company_id'], {})
        res['new_listings'].append({'slug': r['slug'], 'name': r['name_en'], 'maker': c.get('name_en', '')})
    qmakers = {nname(l['manufacturer']) for l in facts.listings.values()}
    for l in res['new_listings']:
        if nname(l['maker']) not in qmakers:
            res['new_manufacturers'].setdefault(l['maker'], []).append(l['slug'])
    seen = led.d['watch']['listings']
    for maker, slugs in sorted(res['new_manufacturers'].items(), key=lambda kv: -len(kv[1])):
        if len(res['checked']) >= max_makers:
            break
        if maker in seen and (parse_dt(seen[maker].get('checked_at')) or now) > now - timedelta(days=7):
            continue
        try:
            found = check_maker_repos(maker, gh)
        except Exception as e:  # noqa: BLE001
            res['errors'].append(f'{maker}: {str(e)[:100]}')
            continue
        seen[maker] = {'checked_at': iso(now), 'slugs': slugs, 'repos': found}
        res['checked'].append(maker)
        for f in found:
            if f['eligible']:
                res['flagged'].append({'maker': maker, 'slugs': slugs, **f})
    return res


def check_maker_repos(maker: str, gh) -> list[dict]:
    toks = [t for t in re.split(r'[^a-z0-9]+', maker.lower()) if len(t) > 2 and t not in ('co', 'ltd', 'inc', 'the', 'robotics', 'robot', 'technology', 'technologies', 'intelligent')]
    if not toks:
        return []
    q = urllib.parse.quote(f'{toks[0]} (urdf OR mjcf OR description OR model) in:name,description')
    items = (gh(f'search/repositories?q={q}&per_page=5&sort=updated') or {}).get('items', [])
    out = []
    for it in items[:3]:
        owner = it['owner']['login'].lower()
        if not any(t in owner.replace('-', '').replace('_', '') for t in toks):
            continue
        repo = it['full_name']
        tree = gh(f'repos/{repo}/git/trees/{urllib.parse.quote(it.get("default_branch") or "HEAD")}?recursive=1') or {}
        files = [x['path'] for x in tree.get('tree', []) if x['path'].lower().endswith(GEOM_EXT)]
        lic = ((it.get('license') or {}).get('spdx_id') or '').lower()
        pin = (gh(f'repos/{repo}/commits/{urllib.parse.quote(it.get("default_branch") or "HEAD")}') or {}).get('sha', '')
        out.append({'repo': repo, 'pin': pin, 'geometry_files': len(files), 'example': files[:3], 'licence': it.get('license') and it['license'].get('spdx_id'),
                    'truncated': bool(tree.get('truncated')), 'eligible': bool(files and lic in PERMISSIVE and pin and not tree.get('truncated'))})
    return out


# --- status ----------------------------------------------------------------------------------

def render_status(s: dict) -> str:
    L = [f'# GRI outreach daily: {s["state"]}', '', f'Run at {s["at"]} ({"DRY RUN: nothing persisted or sent" if s.get("dry") else "real run"}); '
         f'LIVE flag: **{"YES" if s.get("live") else "no"}**, PAUSE: {"YES" if s.get("paused") else "no"}.', '']
    st = s.get('stages', {})
    L += ['| stage | status | detail |', '|---|---|---|']
    for k, v in st.items():
        L.append(f'| {k} | {v["status"]} | {str(v.get("detail", ""))[:300].replace("|", "/")} |')
    plan = s.get('plan') or {}
    if plan:
        L += ['', f'## Plan for {plan.get("date")}: {len(plan.get("new", []))} new makers (cap {plan.get("cap_new")}), {len(plan.get("followups", []))} follow-ups (cap {plan.get("cap_followups")})', '',
              '| # | maker | address | address source | ask |', '|---|---|---|---|---|']
        for i, x in enumerate(plan.get('followups', []) + plan.get('new', []), 1):
            L.append(f'| {i} | {x["kind"]}: {x["maker"]} | {x["address"]} | {x["source_url"] or "(first email)"} | {x["ask"]} |')
        if plan.get('skipped'):
            L += ['', 'Skipped while planning: ' + '; '.join(f'{k} x{v}' for k, v in sorted(plan['skipped'].items(), key=lambda kv: -kv[1]))]
    sr = s.get('send') or {}
    if sr:
        L += ['', '## Send', '', json.dumps({k: v for k, v in sr.items() if k != 'sent'}, ensure_ascii=False)[:600], f'sent: {len(sr.get("sent", []))}']
    w = s.get('watch') or {}
    if w:
        L += ['', '## Watch']
        for c in w.get('licence_changes', []):
            L.append(f'- CHANGE {c["repo"]}: {c["what"]} (pin {c.get("pin") or "n/a"}; listings {", ".join(c.get("slugs", [])[:4])})')
        for f in w.get('flagged', []):
            L.append(f'- **FLAG (possibly eligible, not built)** {f["maker"]}: {f["repo"]} @ {f["pin"]}, {f["geometry_files"]} geometry files, licence {f["licence"]}; '
                     f'listings {", ".join(f["slugs"][:4])}. An agent must verify and run the normal gates.')
        if w.get('new_listings'):
            L.append(f'- {w["new_listings"]} published listing(s) not in the coverage queue; new manufacturers: {w.get("new_manufacturers", 0)}')
        if not (w.get('licence_changes') or w.get('flagged') or w.get('new_listings')):
            L.append('- no changes')
    inbox = s.get('inbox') or {}
    if inbox:
        L += ['', f'## Inbox: {inbox.get("needs_human", 0)} item(s) need an agent/human (see inbox.md)']
    for e in s.get('errors', []):
        L.append(f'- error: {e}')
    return '\n'.join(L) + '\n'


class Run:
    def __init__(self, args, home: Path = HOME_DIR):
        self.a, self.home = args, home
        self.cfg = load_config(home)
        self.now = utcnow()
        self.s = {'at': iso(self.now), 'dry': args.dry, 'state': 'running', 'stages': {}, 'errors': [], 'live': is_live(home), 'paused': paused(home)}
        self.led = Ledger(home / 'ledger.json', persist=not args.dry)
        self.hl = None
        self.facts = None
        self.db = None

    def stage(self, name: str, fn):
        st = self.s['stages'][name] = {'status': 'running', 'detail': '', 'at': iso(utcnow())}
        try:
            r = fn()
            st['status'], st['detail'] = 'ok', r or ''
        except Stop as e:
            st['status'], st['detail'] = 'skipped', str(e)
        except Exception as e:  # noqa: BLE001
            st['status'], st['detail'] = 'error', f'{type(e).__name__}: {str(e)[:300]}'
            self.s['errors'].append(f'{name}: {type(e).__name__}: {str(e)[:200]}')
            log.error('stage %s failed\n%s', name, traceback.format_exc())
        log.info('stage %s -> %s %s', name, st['status'], str(st['detail'])[:200])

    def need_hl(self):
        if self.hl is None:
            self.hl = HL()
        return self.hl

    def execute(self) -> int:
        wanted = set(self.a.stages.split(',')) if self.a.stages else {'a', 'b', 'c', 'd'}
        if self.s['paused']:
            self.s['state'] = 'paused (PAUSE file present): nothing done'
            self.finish()
            return 0
        self.facts = Facts(load_registry(ROOT))
        plan = None
        if 'a' in wanted:
            self.stage('A inbox', self.do_inbox)
        if 'b' in wanted or 'c' in wanted:
            self.stage('B plan', lambda: self.do_plan())
            plan = self.s.get('plan')
        if 'c' in wanted:
            self.stage('C send', lambda: self.do_send(plan))
        if 'd' in wanted:
            self.stage('D watch', self.do_watch)
        bad = [k for k, v in self.s['stages'].items() if v['status'] == 'error']
        self.s['state'] = 'completed with errors in: ' + ', '.join(bad) if bad else 'completed'
        self.finish()
        return 0

    # A
    def do_inbox(self):
        r = stage_inbox(self.led, self.need_hl(), self.facts, self.cfg, self.now)
        need = [x for x in self.led.d['inbox']['seen'].values() if x['cls'] in NEEDS_HUMAN and not x.get('handled')]
        self.s['inbox'] = {'needs_human': len(need), **{k: v for k, v in r.items() if k != 'errors'}}
        for e in r['errors']:
            self.s['errors'].append('inbox: ' + e)
        return f'{r["conversations"]} conversations, {r["hl_new"]} new HighLevel + {r["gh_new"]} new GitHub items {r["classes"]}; {len(need)} need an agent/human' + \
            (f'; {len(r["errors"])} errors' if r['errors'] else '')

    # B
    def do_plan(self):
        if self.db is None:
            self.db = load_db()
        cache_path = self.home / 'contact-cache.json'
        cache = read_json(cache_path, {}) or {}
        hl = None
        try:
            hl = self.need_hl()
        except Exception as e:  # noqa: BLE001
            self.s['errors'].append(f'plan: HighLevel client unavailable: {e}')
        outbox = self.home / ('outbox-dry' if self.a.dry else 'outbox')
        plan = stage_plan(self.led, hl, self.facts, self.db, self.cfg, self.now, Fetcher().get, cache, outbox)
        write_json(cache_path, cache)
        self.s['plan'] = plan
        for e in plan['errors']:
            self.s['errors'].append('plan: ' + e)
        return f'{len(plan["new"])} new + {len(plan["followups"])} follow-ups planned from {plan["examined"]} makers examined'

    # C
    def do_send(self, plan):
        if not plan:
            raise Stop('no plan (stage B did not run or failed)')
        r = stage_send(self.led, self.need_hl(), plan, self.cfg, utcnow, self.home, dry=self.a.dry, persist=self.led.save)
        self.s['send'] = r
        if r['sent'] and not self.a.dry:
            self.s['registry'] = publish_registry(self.led, utcnow())
        if is_live(self.home) and not paused(self.home) and not self.a.dry and in_send_window(utcnow(), self.cfg)[0]:
            try:
                r['bumps'] = stage_bumps(self.led, self.cfg, utcnow())
                self.led.save()
            except Exception as e:  # noqa: BLE001
                r['bump_error'] = f'{type(e).__name__}: {str(e)[:120]}'
        if r.get('stopped'):
            self.s['errors'].append('send stopped: ' + r['stopped'])
        return f'sent {len(r["sent"])}' + (f'; STOPPED: {r["stopped"]}' if r.get('stopped') else '') + (f'; not sent: {r["skipped"]}' if r.get('skipped') else '')

    # D
    def do_watch(self):
        w = self.s['watch'] = {}
        det = []
        last = parse_dt(self.led.d['watch'].get('licences_at'))
        if self.a.force_watch or not last or last < self.now - timedelta(days=6):
            r = stage_watch_licences(self.led, self.facts, self.now)
            w['licence_changes'] = r['changes']
            det.append(f'licences: {r["checked"]} repos checked ({r["baseline"]} baseline), {len(r["changes"])} change(s), {len(r["errors"])} errors')
            for e in r['errors'][:5]:
                self.s['errors'].append('watch: ' + e)
        else:
            det.append(f'licences: next check {last + timedelta(days=7):%Y-%m-%d}')
        if self.db is None:
            self.db = load_db()
        r = stage_watch_listings(self.led, self.db, self.facts, self.now)
        w.update({'new_listings': len(r['new_listings']), 'new_manufacturers': len(r['new_manufacturers']), 'flagged': r['flagged']})
        det.append(f'listings: {len(r["new_listings"])} published but not in queue, {len(r["flagged"])} flagged')
        return '; '.join(det)

    def finish(self):
        s = self.s
        suffix = '-dry' if self.a.dry else ''
        if not self.a.dry:
            self.led.d['runs'] = (self.led.d['runs'] + [{'at': s['at'], 'state': s['state']}])[-60:]
            self.led.save()
        write_json(self.home / f'status{suffix}.json', s)
        write_atomic(self.home / f'status{suffix}.md', render_status(s))
        write_atomic(self.home / f'inbox{suffix}.md', render_inbox(self.led, self.now))


def ack(ids: list[str], home: Path = HOME_DIR) -> int:
    led = Ledger(home / 'ledger.json')
    seen = led.d['inbox']['seen']
    todo = list(seen) if ids == ['all'] else ids
    n = 0
    for i in todo:
        if i in seen and not seen[i].get('handled'):
            seen[i]['handled'] = True
            seen[i]['handled_at'] = iso(utcnow())
            n += 1
    led.save()
    write_atomic(home / 'inbox.md', render_inbox(led, utcnow()))
    print(f'acknowledged {n} item(s)')
    return 0


def setup_logging(home: Path = HOME_DIR) -> None:
    home.mkdir(parents=True, exist_ok=True)
    log.setLevel(logging.INFO)
    if log.handlers:
        return
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    fh = logging.handlers.RotatingFileHandler(home / 'outreach.log', maxBytes=1_000_000, backupCount=5)
    fh.setFormatter(fmt)
    log.addHandler(fh)
    if sys.stdout.isatty():
        h = logging.StreamHandler()
        h.setFormatter(fmt)
        log.addHandler(h)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--stages', default='')
    ap.add_argument('--force-watch', action='store_true')
    ap.add_argument('--ack', nargs='+', metavar='ID')
    a = ap.parse_args(argv)
    setup_logging()
    if a.ack:
        return ack(a.ack)
    if paused():
        log.info('PAUSE file present: exiting')
        if not a.dry:
            write_atomic(HOME_DIR / 'status.md', f'# GRI outreach daily: paused\n\nPAUSE file present at {iso(utcnow())}; remove it to resume.\n')
        return 0
    lock = acquire_lock()
    if not lock:
        log.info('another run holds the lock: exiting')
        return 0
    try:
        return Run(a).execute()
    finally:
        lock.close()


if __name__ == '__main__':
    sys.exit(main())
