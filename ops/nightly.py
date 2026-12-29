"""Unattended nightly run of the GRI 3D model pipeline (launchd agent com.gri.models.nightly, 03:30).

  python ops/nightly.py            real run
  python ops/nightly.py --dry      read-only walk through every stage; nothing is reviewed, deployed,
                                   pushed or published (status goes to status-dry.json)
  options: --keys a,b              only these packages (a dry run then ignores the staged-state filter)
           --max-candidates N      packages handled per run (default 6)

Kill switch: if ~/.local/share/gri-models/PAUSE exists the job exits at once (and between stages).
Status: ~/.local/share/gri-models/status.json and status.md; rotating log nightly.log in the same folder.

What it does with the packages that agents have *staged* (asset_states stage `awaiting_review`, or
`ready_to_publish`, with the built package in this checkout). It never discovers, builds or edits packages.

  1. preflight   lock, toolkit checkout current and gate code unmodified, Mac idle, site healthy, database,
                 publication token, reviewer CLI, reviewer quota note. A problem -> `blocked: <reason>`.
  2. reviews     packets, then visual and evidence reviews that are missing for the current version.
  3. notice      a ready package whose licence notice is not live yet: add it to public/licenses/3d-models.txt
                 in a fresh site worktree cut from origin/main, scoped commit, normal push, `vercel deploy --prod`,
                 wait for READY, compare the live file. Anything unsafe or diverged stops and is recorded.
  4. publish     gates are re-evaluated in this process; only packages whose gates A-H all pass (and whose notice
                 is live) go to `review.run decide --publish`, which keeps its own canary, batch, smoke test and
                 automatic rollback. Everything else only gets `decide` (records the stage, never publishes).
  5. records     queue row live, per-package README (readmes.page), index row, counts, release record, review
                 records: scoped commit in a fresh worktree from origin/main, fast-forward push over HTTP/1.1.

Gates are never weakened here: this script only calls the existing gate and publication code, adds checks of
its own (token-exact notice match, gate code unmodified, toolkit current), and never forces anything.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import logging
import logging.handlers
import os
import re
import shutil
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nightly_git import (Blocked, commit_scoped, fetch, git, is_ancestor, lists, notice_edit,  # noqa: E402
                         notice_group, prepare_worktree, safe_push, sh, vercel_deploy)

ROOT = Path(__file__).resolve().parents[1]
GRI = Path.home() / 'Projects' / 'GRI'
PIPELINE = GRI / 'data' / 'pipeline'
SITE = GRI / 'site'
SITE_WT = GRI / 'worktrees' / 'models-nightly-site'
REL_WT = GRI / 'worktrees' / 'models-nightly-release'
HOME_DIR = Path(os.environ.get('GRI_MODELS_HOME') or Path.home() / '.local' / 'share' / 'gri-models')
PUBLIC_SITE = 'https://globalrobotindex.com'
GATE_CODE = ['gri_models/review', 'gri_models/copyleft.py', 'gri_models/policy.py', 'gri_models/publish.py',
             'gri_models/licenses.py', 'gri_models/__init__.py']
STATES = ('awaiting_review', 'ready_to_publish')
ALL_GATES = 'ABCDEFGH'
MAX_FILE = 20_000_000
log = logging.getLogger('gri-nightly')


def now() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


# --- kill switch, lock ------------------------------------------------------------------------

def paused() -> bool:
    return (HOME_DIR / 'PAUSE').exists()


def acquire_lock():
    """Exclusive non-blocking flock; released by the OS when the process ends, so a crash never leaves a stale lock."""
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    f = open(HOME_DIR / 'nightly.lock', 'a+')
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    f.seek(0)
    f.truncate()
    f.write(f'{os.getpid()} {now()}\n')
    f.flush()
    return f


# --- gate decisions (pure, testable) ----------------------------------------------------------

def gate_string(G: dict) -> str:
    return ''.join(k if x['pass'] else ('?' if x['pass'] is None else '-') for k, x in G.items())


def classify(keys, evaluate, version_of, manifest_of) -> dict:
    """Read-only. cat: ready | notice (only the public licence notice is missing) | awaiting | other."""
    out = {}
    for k in keys:
        try:
            v = version_of(k)
            G, stage, reason = evaluate(k, v)
        except Exception as x:  # noqa: BLE001
            out[k] = {'cat': 'other', 'stage': 'error', 'gates': '', 'reason': f'{type(x).__name__}: {str(x)[:160]}'}
            continue
        full = all(g in G for g in ALL_GATES)
        cat = 'other'
        if stage == 'ready_to_publish' and full and all(G[g]['pass'] is True for g in ALL_GATES):
            cat = 'ready'
        elif stage == 'awaiting_review':
            cat = 'awaiting'
        elif full and G['H']['pass'] is False and all(G[g]['pass'] is True for g in 'ABCDEFG') \
                and 'notice listed: False' in G['H']['note']:
            m = manifest_of(k)
            if all([m.get('source'), m.get('source_url'), m.get('license'), (m.get('provenance') or {}).get('commit'),
                    (m.get('fidelity') or {}).get('label')]):
                cat = 'notice'
        out[k] = {'cat': cat, 'version': v, 'stage': stage, 'gates': gate_string(G), 'reason': reason[:200]}
    return out


def publishable(keys, evaluate, version_of) -> tuple[list[str], dict]:
    """Final refusal check right before publication. A package passes only if the gate code says
    ready_to_publish AND every gate A-H is a hard True (False and None/uncertain both refuse)."""
    ok, refused = [], {}
    for k in keys:
        try:
            G, stage, _ = evaluate(k, version_of(k))
        except Exception as x:  # noqa: BLE001
            refused[k] = f'gate evaluation failed: {type(x).__name__}: {str(x)[:120]}'
            continue
        bad = [g for g in ALL_GATES if (G.get(g) or {}).get('pass') is not True]
        if stage != 'ready_to_publish' or bad:
            refused[k] = f'stage {stage}; gates not passing: {"".join(bad) or "-"}'
        else:
            ok.append(k)
    return ok, refused


# --- status -----------------------------------------------------------------------------------

def _write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(text)
    os.replace(tmp, path)


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def render_md(s: dict) -> str:
    L = [f"# GRI models nightly: {s['state']}", '',
         f"- Run `{s['run_id']}` ({'DRY RUN' if s['dry'] else 'real'}), started {s['started']}, finished {s.get('finished') or 'running'}",
         f"- Staged candidates: {', '.join(s['candidates']) or 'none'}",
         f"- Reviewed this run: {', '.join(s['reviewed']) or 'none'}",
         f"- Published: {', '.join(s['published']) or 'none'}",
         f"- Rolled back (smoke failed): {', '.join(s['rolled_back']) or 'none'}",
         f"- Records pushed: {s['records'] or 'none'}"]
    if s['blockers']:
        L += ['', '## Blockers'] + [f'- blocked: {b}' for b in s['blockers']]
    if s['warnings']:
        L += ['', '## Warnings'] + [f'- {w}' for w in s['warnings']]
    L += ['', '## Stages', '', '| stage | result | detail |', '|---|---|---|']
    for n, st in s['stages'].items():
        L.append(f"| {n} | {st['status']} | {str(st['detail'])[:300].replace('|', '/')} |")
    L += ['', 'Pause: `touch ~/.local/share/gri-models/PAUSE` (remove the file to resume). Log: nightly.log in this folder.', '']
    return '\n'.join(L)


# --- the run ----------------------------------------------------------------------------------

class Run:
    def __init__(self, dry: bool = False, keys: list[str] | None = None, max_candidates: int = 6):
        self.dry, self.only, self.max = dry, keys or [], max_candidates
        self.name = 'status-dry' if dry else 'status'
        self.persist_path = HOME_DIR / 'state.json'
        self.persist = read_json(self.persist_path, {'pending_records': []})
        self.s = {'run_id': time.strftime('%Y%m%d-%H%M%S'), 'dry': dry, 'state': 'running', 'started': now(),
                  'finished': None, 'candidates': [], 'reviewed': [], 'published': [], 'rolled_back': [],
                  'records': '', 'blockers': [], 'warnings': [], 'stages': {}, 'classification': {}}
        self.website = SITE_WT if SITE_WT.exists() else SITE
        self.rr = self.state = self.gates = None
        self.cands: list[str] = []
        self.cls: dict = {}
        self.notice_info: dict = {}
        self.smoke: dict = {}
        self.fatal = False

    # status ------------------------------------------------------------------------------
    def save(self) -> None:
        HOME_DIR.mkdir(parents=True, exist_ok=True)
        _write(HOME_DIR / f'{self.name}.json', json.dumps(self.s, indent=1, ensure_ascii=False))
        _write(HOME_DIR / f'{self.name}.md', render_md(self.s))
        _write(self.persist_path, json.dumps(self.persist, indent=1))

    def block(self, reason: str, fatal: bool = False) -> None:
        log.warning('blocked: %s', reason)
        (self.s['warnings'] if self.dry and fatal else self.s['blockers']).append(reason)

    def stage(self, name: str, fn) -> None:
        st = self.s['stages'][name] = {'status': 'running', 'detail': '', 'at': now()}
        self.save()
        log.info('stage %s', name)
        try:
            st['detail'] = fn() or ''
            st['status'] = 'ok'
        except Blocked as b:
            st['status'], st['detail'] = 'blocked', b.reason
            self.block(b.reason, b.fatal)
            self.fatal = self.fatal or (b.fatal and not self.dry)
        except Exception as x:  # noqa: BLE001
            log.error('stage %s crashed:\n%s', name, traceback.format_exc())
            st['status'], st['detail'] = 'error', f'{type(x).__name__}: {str(x)[:300]}'
            self.block(f'{name} crashed: {type(x).__name__}: {str(x)[:200]}', fatal=True)
            self.fatal = True
        log.info('stage %s -> %s %s', name, st['status'], str(st['detail'])[:200])
        self.save()

    def py(self, *args: str, timeout: int = 3600) -> tuple[int, str]:
        env = {**os.environ, 'PYTHONPATH': f'{ROOT}:{PIPELINE}', 'GRI_WEBSITE': str(self.website),
               'PYTHONUNBUFFERED': '1'}
        rc, out = sh([sys.executable, '-u', '-m', 'gri_models.review.run', *args], cwd=ROOT, env=env, timeout=timeout)
        for line in out.splitlines()[-80:]:
            log.info('  | %s', line[:300])
        return rc, out

    def flt(self, keys) -> str:
        return ','.join('=' + k for k in keys)

    # execution ---------------------------------------------------------------------------
    def execute(self) -> int:
        self.save()
        steps = [('preflight', self.st_preflight), ('discover', self.st_discover), ('reviews', self.st_reviews),
                 ('notice', self.st_notice), ('publish', self.st_publish), ('records', self.st_records)]
        for name, fn in steps:
            if paused():
                self.block('PAUSE file appeared during the run; stopped before ' + name)
                break
            if self.fatal:
                self.s['stages'][name] = {'status': 'skipped', 'detail': 'earlier fatal blocker', 'at': now()}
                continue
            self.stage(name, fn)
        crashed = any(st['status'] == 'error' for st in self.s['stages'].values())
        b = self.s['blockers']
        if self.fatal and b:
            state = f'blocked: {b[0]}'
        elif b:
            state = 'partial, blocked: ' + '; '.join(b)[:300]
        elif not self.cands:
            state = 'no candidates staged'
        else:
            state = 'ok'
        self.s['state'] = ('dry run: ' if self.dry else '') + state
        self.s['finished'] = now()
        self.persist['last_state'] = self.s['state']
        if not self.dry:
            self.persist['last_run'] = self.s['finished']
            with open(HOME_DIR / 'history.jsonl', 'a') as h:
                h.write(json.dumps({k: self.s[k] for k in ('run_id', 'state', 'started', 'finished', 'candidates',
                                                           'reviewed', 'published', 'rolled_back')}) + '\n')
        self.save()
        return 1 if crashed else 0

    # 1 preflight -------------------------------------------------------------------------
    def st_preflight(self) -> str:
        problems = root_problems(ROOT, merge=not self.dry) + machine_problems()
        if not problems or self.dry:  # the job-owned site worktree (detached at origin/main) holds the notice file the gates read
            try:
                prepare_worktree(SITE, SITE_WT)
                self.website = SITE_WT
            except Blocked as b:
                problems.append(f'site worktree: {b.reason}')
        os.environ['GRI_WEBSITE'] = str(self.website)
        for p in (str(ROOT), str(PIPELINE)):
            if p not in sys.path:
                sys.path.insert(0, p)
        from gri_models.review import gates, run as rr, state
        self.rr, self.state, self.gates = rr, state, gates
        if not problems or self.dry:
            if hp := rr.healthy(rr.SITE):
                problems.append(f'site not healthy: {hp}')
            try:
                state.rest('GET', 'asset_states?select=key&limit=1')
            except Exception as x:  # noqa: BLE001
                problems.append(f'database unreachable: {type(x).__name__}')
            if not rr._secret('gri-publish-token', 'GRI_PUBLISH_TOKEN'):
                problems.append('publication token missing')
            if not shutil.which('opencode'):
                problems.append('opencode CLI not on PATH: reviewers cannot run')
            until = self.persist.get('quota_until')
            if until and until > now() and not self.dry:
                problems.append(f'reviewer quota was reached earlier; retry after {until}')
        if problems:
            raise Blocked('; '.join(problems), fatal=True)
        return f'site healthy, toolkit current at {git(ROOT, "rev-parse", "--short", "HEAD")[1]}, website notice file from {self.website}'

    # 2 discovery -------------------------------------------------------------------------
    def st_discover(self) -> str:
        rr, state = self.rr, self.state
        local = {e['key'] for e in rr.entries()}
        rows = state.rest('GET', f"asset_states?select=key,stage,version&stage=in.({','.join(STATES)})&order=key")
        staged = {r['key']: r['stage'] for r in rows}
        keys = [k for k in sorted(staged) if k in local]
        away = sorted(set(staged) - local)
        if self.only:
            keys = [k for k in self.only if k in local and (self.dry or k in staged)]
        self.cands = keys[:self.max]
        self.s['candidates'] = self.cands
        extra = f'; staged elsewhere, not in this checkout: {away}' if away else ''
        if len(keys) > self.max:
            extra += f'; {len(keys) - self.max} more wait for the next run'
        return (f'{len(self.cands)} staged: {self.cands}' if self.cands else 'no candidates staged') + extra

    # 3 reviews ---------------------------------------------------------------------------
    def st_reviews(self) -> str:
        if not self.cands:
            return 'no candidates staged'
        rr, gates, state = self.rr, self.gates, self.state
        need_packets = [k for k in self.cands if not rr.fresh(k)]
        before = {k: self.review_files(k) for k in self.cands}
        if self.dry:
            return f'would run packets for {need_packets or "none (all fresh)"}; visual/evidence only where missing for the current version'
        notes = []
        if need_packets:
            rc, out = self.py('packets', self.flt(need_packets), '--jobs', '1', timeout=1800 * len(need_packets) + 300)
            notes.append(f'packets rc={rc}')
        ready = [k for k in self.cands if rr.fresh(k)]
        stop = ''
        for role in ('visual', 'evidence'):
            todo = []
            for k in ready:
                v = state.version(k)
                if not gates.latest(k, role, v, gates.basis_of(k) if role == 'evidence' else None):
                    todo.append(k)
            if not todo or stop:
                continue
            rc, out = self.py(role, self.flt(todo), '--max', str(len(todo)), timeout=3000 * len(todo) + 300)
            notes.append(f'{role} {todo} rc={rc}')
            if 'reviewer quota reached' in out:
                stop = 'reviewer quota reached'
                self.persist['quota_until'] = (datetime.now(timezone.utc) + timedelta(hours=6)).strftime('%Y-%m-%dT%H:%M:%SZ')
                self.block('reviewer quota reached; remaining reviews wait for the next run')
        self.s['reviewed'] = [k for k in self.cands if self.review_files(k) > before[k]]
        return '; '.join(notes) or 'all reviews already present'

    def review_files(self, key: str) -> int:
        d = ROOT / 'review' / key / 'reviews'
        return len(list(d.glob('*.json'))) if d.exists() else 0

    # classification, shared by notice and publish ---------------------------------------------
    def classify(self) -> dict:
        def manifest_of(k):
            return json.loads((ROOT / 'robots' / k / 'manifest.json').read_text())
        self.cls = classify(self.cands, self.gates.evaluate, self.state.version, manifest_of)
        self.s['classification'] = {k: f"{v['cat']} {v['stage']} {v['gates']}" for k, v in self.cls.items()}
        return self.cls

    # 4 notice ----------------------------------------------------------------------------
    def st_notice(self) -> str:
        if not self.cands:
            return 'no candidates staged'
        cls = self.classify()
        need = [k for k, v in cls.items() if v['cat'] in ('ready', 'notice')]
        if not need:
            return 'no candidate needs a licence notice check: ' + ', '.join(f"{k}={v['cat']}" for k, v in cls.items())
        live = self.live_notice()
        missing = [k for k in need if not lists(live, k)]
        self.notice_info = {k: {'live': k not in missing} for k in need}
        if not missing:
            return f'notice already live for {need}'
        if self.dry:
            wt_text = (self.website / 'public' / 'licenses' / '3d-models.txt').read_text()
            plan = {}
            for k in missing:
                plan[k] = 'present in site checkout, deploy only' if lists(wt_text, k) else notice_edit(
                    wt_text, notice_group(k, ROOT), k)[1]
            return f'would deploy notice for {plan}'
        return self.deploy_notice(missing)

    def live_notice(self) -> str:
        code, raw = self.rr._http('GET', f'{PUBLIC_SITE}/licenses/3d-models.txt', timeout=120)
        if code != 200:
            raise Blocked(f'cannot read the live licence notice (HTTP {code}); not publishing anything new')
        return raw.decode('utf-8', 'replace')

    def deploy_notice(self, missing: list[str]) -> str:
        wt = SITE_WT
        head = prepare_worktree(SITE, wt)
        path = wt / 'public' / 'licenses' / '3d-models.txt'
        old = path.read_text()
        text, modes = old, {}
        for k in missing:
            text, modes[k] = notice_edit(text, notice_group(k, ROOT), k)
        commit = head
        if text != old:
            path.write_text(text)
            commit = commit_scoped(wt, ['public/licenses/3d-models.txt'],
                                   f'Add 3D model licence notice for {", ".join(missing)} (nightly publication)')
            safe_push(wt)
        elif git(wt, 'rev-list', '--count', 'origin/main..HEAD')[1] not in ('', '0'):
            safe_push(wt)
        dep = vercel_deploy(wt, SITE)
        want = path.read_bytes()
        for _ in range(12):
            code, raw = self.rr._http('GET', f'{PUBLIC_SITE}/licenses/3d-models.txt', timeout=120)
            if code == 200 and raw == want:
                break
            time.sleep(15)
        else:
            raise Blocked('live licence notice does not match the committed file after deploy')
        for k in missing:
            if not lists(want.decode('utf-8', 'replace'), k):
                raise Blocked(f'{k} not listed in the deployed notice')
            self.notice_info[k] = {'live': True, 'mode': modes.get(k), 'commit': commit, 'deployment': dep.get('id'),
                                   'url': dep['url'], 'state': dep['state'], 'bytes': len(want),
                                   'sha256': hashlib.sha256(want).hexdigest()}
        return f'deployed notice for {modes} at {commit[:10]} ({dep["url"]}, {dep["state"]})'

    # 5 publish ---------------------------------------------------------------------------
    def st_publish(self) -> str:
        if not self.cands:
            return 'no candidates staged'
        cls = self.classify()
        # decide (no publish) for everything that has both reviews and is not waiting on a notice
        recordable = [k for k, v in cls.items() if v['cat'] == 'other' and v['stage'] not in ('awaiting_review', 'error')]
        cand = [k for k, v in cls.items() if v['cat'] in ('ready', 'notice')]
        ok, refused = publishable(cand, self.gates.evaluate, self.state.version)
        live = self.live_notice() if ok else ''
        for k in list(ok):
            if not lists(live, k):
                ok.remove(k)
                refused[k] = 'licence notice not live on the site'
        notes = [f'refused {k}: {r}' for k, r in refused.items()]
        if self.dry:
            return f'would record stage for {recordable}; would publish {ok}; ' + '; '.join(notes)
        if recordable:
            self.py('decide', self.flt(recordable), timeout=1800)
        if not ok:
            return 'nothing to publish' + ('; ' + '; '.join(notes) if notes else '')
        if hp := self.rr.healthy(self.rr.SITE):
            raise Blocked(f'site not healthy before publication ({hp}); nothing published')
        rc, out = self.py('decide', self.flt(ok), '--publish', timeout=3600 + 600 * len(ok))
        for k in ok:
            if f'{k}: smoke ok' in out:
                self.smoke[k] = 'ok'
            elif f'{k}: SMOKE FAILED' in out:
                self.s['rolled_back'].append(k)
                self.block(f'{k}: smoke test failed after publication, rolled back by the publication service')
        for k in ok:
            row = self.state.get(k) or {}
            if row.get('stage') == 'published' and row.get('version') == self.state.version(k) and self.smoke.get(k) == 'ok':
                self.s['published'].append(k)
        return f'decide --publish {ok}: published {self.s["published"]}, rc={rc}; ' + '; '.join(notes)

    # 6 records ---------------------------------------------------------------------------
    def st_records(self) -> str:
        items = {i['key']: i for i in self.persist.get('pending_records', [])}
        for k in self.s['reviewed']:
            items.setdefault(k, {'key': k, 'publish': False})
        for k in self.s['published']:
            items[k] = {'key': k, 'publish': True, 'version': self.state.version(k), 'run': self.s['run_id'],
                        'notice': self.notice_info.get(k), 'smoke': self.smoke.get(k)}
        if not items:
            return 'nothing to record'
        if self.dry:
            return f'would commit and push records for {sorted(items)}'
        self.persist['pending_records'] = list(items.values())
        self.save()
        done = self.write_records(list(items.values()))
        self.persist['pending_records'] = []
        self.s['records'] = done
        return done

    def write_records(self, items: list[dict]) -> str:
        rr_state = self.state
        publish = []
        for it in items:  # a pending item counts as published only if the database still says so
            if it['publish']:
                row = rr_state.get(it['key']) or {}
                if row.get('stage') == 'published' and row.get('version') == it.get('version'):
                    publish.append(it)
                else:
                    it['publish'] = False
        prepare_worktree(ROOT, REL_WT)
        base = git(ROOT, 'merge-base', 'HEAD', 'origin/main')[1]
        files: dict[str, bytes] = {}
        for it in items:
            for p in scoped_files(ROOT, it['key'], include_package=it['publish']):
                files[p] = (ROOT / p).read_bytes()
        conflicts = [p for p in files if conflicting(ROOT, base, REL_WT, p, files[p])]
        if conflicts:
            raise Blocked(f'records not committed: origin/main changed these files differently: {conflicts[:5]}')
        paths = []
        for p, data in files.items():
            t = REL_WT / p
            if not t.exists() or t.read_bytes() != data:
                t.parent.mkdir(parents=True, exist_ok=True)
                t.write_bytes(data)
            paths.append(p)
        for it in publish:
            paths += self.publication_records(it)
        paths = sorted(set(paths))
        names = ', '.join(sorted(i['key'] for i in items))
        msg = (f'Nightly publication records: {", ".join(i["key"] for i in publish)}' if publish
               else f'Nightly review records: {names}')
        commit = commit_scoped(REL_WT, paths, msg)
        if not commit:
            return f'records for {names} already on origin/main'
        safe_push(REL_WT)
        return f'{commit[:10]} pushed to main ({names})'

    def publication_records(self, it: dict) -> list[str]:
        """README page, index row, queue row + counts and the release record of one published package (in REL_WT)."""
        from gri_models import readmes
        key, state = it['key'], self.state
        m = json.loads((ROOT / 'robots' / key / 'manifest.json').read_text())
        slug = m.get('robot') or m.get('slug') or key
        v = it['version']
        name = readmes._names([slug]).get(slug, slug)
        out = []
        (REL_WT / 'robots' / key / 'README.md').write_text(readmes.page(key, m, name, v))
        out.append(f'robots/{key}/README.md')
        idx = REL_WT / 'robots' / 'README.md'
        if idx.exists():
            idx.write_text(index_mark_live(idx.read_text(), key, name, m))
            out.append('robots/README.md')
        q = REL_WT / 'registry' / 'coverage-queue.json'
        qnote = 'queue not present'
        if q.exists() and not m.get('asset'):
            new, qnote = queue_live(q.read_text(), slug, m.get('provenance') or {}, now())
            q.write_text(new)
            out.append('registry/coverage-queue.json')
        row = state.get(key) or {}
        rec = {'key': key, 'slug': slug, 'version': v, 'published_by': 'nightly unattended run', 'run': it.get('run'),
               'recorded': now(), 'stage': row.get('stage'), 'gates': {g: (x or {}).get('pass') for g, x in (row.get('gates') or {}).items()},
               'reviews': {role: review_digest(self.gates.latest(key, role, v, self.gates.basis_of(key) if role == 'evidence' else None))
                           for role in ('visual', 'evidence')},
               'notice': it.get('notice'), 'smoke': it.get('smoke'), 'queue': qnote}
        rp = f'registry/nightly-release-{key}-{v}.json'
        (REL_WT / rp).write_text(json.dumps(rec, indent=2, ensure_ascii=False) + '\n')
        return out + [rp]


def review_digest(rec: dict | None) -> dict | None:
    if not rec:
        return None
    return {'model': rec.get('model'), 'session': rec.get('session'), 'verdict': (rec.get('result') or {}).get('verdict'),
            'sha256': hashlib.sha256(json.dumps(rec, sort_keys=True).encode()).hexdigest()}


def scoped_files(root: Path, key: str, include_package: bool) -> list[str]:
    """Non-ignored files of this package's review folder (and, once published, its package folder)."""
    dirs = [f'review/{key}'] + ([f'robots/{key}'] if include_package else [])
    rc, out = git(root, 'ls-files', '-co', '--exclude-standard', '--', *dirs)
    res = []
    for p in out.splitlines():
        f = root / p
        if f.is_symlink() or not f.is_file():
            continue
        if f.stat().st_size > MAX_FILE:
            raise Blocked(f'{p} is larger than {MAX_FILE // 1_000_000} MB; not committing automatically')
        res.append(p)
    return res


def conflicting(root: Path, base: str, wt: Path, p: str, ours: bytes) -> bool:
    """True when origin/main holds this file in a state that is neither ours nor the common ancestor's."""
    t = wt / p
    if not t.exists() or t.read_bytes() == ours:
        return False
    rc, theirs = git(wt, 'rev-parse', f'HEAD:{p}')
    rc2, basev = git(root, 'rev-parse', f'{base}:{p}') if base else (1, '')
    return not (rc2 == 0 and rc == 0 and theirs == basev)


def index_mark_live(text: str, key: str, name: str, m: dict) -> str:
    from gri_models import readmes
    row = re.compile(rf'^(\| \[[^\]]*\]\({re.escape(key)}/\) .*)\| (?:no|\[robot page\]\([^)]*\)) \|$', re.M)
    if row.search(text):
        return row.sub(lambda mo: f'{mo.group(1)}| {readmes._showcase(m, key, "live")} |', text, count=1)
    if re.search(rf'\]\({re.escape(key)}/\)', text):
        return text  # already listed as live
    new = readmes.index([(key, m, name, 'live')]).splitlines()[-1]
    lines = text.splitlines()
    pos = next((i for i, ln in enumerate(lines) if ln.startswith('| [') and
                re.match(r'\| \[([^\]]*)\]', ln).group(1).lower() > name.lower()), None)
    if pos is None:
        lines.append(new)
    else:
        lines.insert(pos, new)
    out = '\n'.join(lines) + '\n'
    return re.sub(r'^(\d+) packages\.', lambda mo: f'{int(mo.group(1)) + 1} packages.', out, count=1, flags=re.M)


def queue_live(text: str, slug: str, prov: dict, stamp: str) -> tuple[str, str]:
    d = json.loads(text)
    row = next((x for x in d['listings'] if x['slug'] == slug), None)
    if not row:
        return text, f'no queue row for {slug}'
    old = row['status']
    if old == 'live':
        return text, 'queue row already live'
    row['status'] = 'live'
    row['blocker'] = None
    if prov.get('repository') and prov.get('commit'):
        row['source'] = f"git:{prov['repository']}@{prov['commit']}:{prov.get('file') or ''}"
    c = d['counts']
    c[old] = max(0, c.get(old, 1) - 1)
    c['live'] = c.get('live', 0) + 1
    d['generated'] = stamp
    return json.dumps(d, indent=2, ensure_ascii=False) + '\n', f'queue {old} -> live'


# --- preflight helpers ------------------------------------------------------------------------

def root_problems(root: Path, merge: bool = True) -> list[str]:
    """The toolkit checkout must hold the current gate code, unmodified."""
    p = []
    try:
        fetch(root)
    except Blocked as b:
        return [b.reason]
    if not is_ancestor(root, 'origin/main', 'HEAD'):
        if merge and is_ancestor(root, 'HEAD', 'origin/main'):
            git(root, 'merge', '--ff-only', 'origin/main')
        if not is_ancestor(root, 'origin/main', 'HEAD'):
            p.append('toolkit checkout is not up to date with origin/main (gate code may be outdated)')
    dirty = git(root, 'status', '--porcelain', '--', *GATE_CODE)[1]
    if dirty:
        p.append('uncommitted changes in gate/publication code: ' + ' '.join(ln.split()[-1] for ln in dirty.splitlines())[:200])
    return p


def machine_problems() -> list[str]:
    p = []
    try:
        if os.getloadavg()[0] > 14:
            p.append(f'machine busy (load {os.getloadavg()[0]:.0f})')
        st = os.statvfs(str(ROOT))
        if st.f_bavail * st.f_frsize < 20e9:
            p.append('less than 20 GB free disk')
        rc, batt = sh(['pmset', '-g', 'batt'], timeout=20)
        if rc == 0 and 'Battery Power' in batt:
            p.append('on battery power')
    except Exception:  # noqa: BLE001 - a failed probe must not look like a problem with the pipeline
        pass
    return p


def setup_logging() -> None:
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    log.setLevel(logging.INFO)
    if log.handlers:
        return
    fmt = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
    fh = logging.handlers.RotatingFileHandler(HOME_DIR / 'nightly.log', maxBytes=1_000_000, backupCount=5)
    fh.setFormatter(fmt)
    log.addHandler(fh)
    if sys.stdout.isatty():
        sh_ = logging.StreamHandler()
        sh_.setFormatter(fmt)
        log.addHandler(sh_)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--keys', default='')
    ap.add_argument('--max-candidates', type=int, default=6)
    a = ap.parse_args(argv)
    setup_logging()
    if paused():
        log.info('PAUSE file present: exiting')
        if not a.dry:
            s = read_json(HOME_DIR / 'status.json', {})
            s.update({'state': 'paused (PAUSE file present)', 'paused_at': now()})
            _write(HOME_DIR / 'status.json', json.dumps(s, indent=1))
            _write(HOME_DIR / 'status.md', f'# GRI models nightly: paused\n\nPAUSE file present at {now()}; '
                   'remove it to resume. Details of the last run: status.json history.jsonl.\n')
        return 0
    lock = acquire_lock()
    if not lock:
        log.info('another run holds the lock: exiting')
        return 0
    try:
        return Run(a.dry, [k for k in a.keys.split(',') if k], a.max_candidates).execute()
    finally:
        lock.close()


if __name__ == '__main__':
    sys.exit(main())
