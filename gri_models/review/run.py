"""Independent review loop for built packages. Production (this toolkit, run by the production agent)
never approves its own output: reviews come from other model families through `opencode run`
(agent `reviewer`, fresh session, evidence files only), and publication is decided by the gates.

  python -m gri_models.review.run packets  [filter] [--jobs N] [--force]   evidence packets (renders, facts, viewer test)
  python -m gri_models.review.run refs     [filter]                         re-collect reference images, rebuild the sheet
  python -m gri_models.review.run facts    [filter]                         reload GRI listing data and specs into the packets
  python -m gri_models.review.run visual   [filter] [--model M] [--max N] [--retry-uncertain] [--redo]
  python -m gri_models.review.run evidence [filter] [--model M] [--max N] [--retry-uncertain] [--redo]
  python -m gri_models.review.run decide   [filter] [--publish] [--site URL]
  python -m gri_models.review.run status

decide: evaluates gates A-H for the current version, records the stage (asset_states/asset_events),
uploads ready versions as immutable files (models/<key>--<version>.glb, table asset_versions) and,
with --publish, asks the website publication service to put them live, smoke-tests the live page and
rolls back automatically when the smoke test fails. A canary batch runs first (app_settings.autopublish).
A visual review that was not a pass is redone when new reference images arrive; an evidence review is
redone when the GRI listing data it compared has changed since (facts -> listing_sha). --redo asks for a
new review of the filtered keys anyway (for example after a criterion was reworded).
"""
from __future__ import annotations

import calendar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import gates, reviewers, state

ROOT = Path(__file__).resolve().parents[2]
SECRETS = Path.home() / '.config' / 'opencode' / 'secrets'
SITE = 'https://globalrobotindex.com'
MAX_ATTEMPTS = 3
LIMIT_WORDS = ('usage limit', 'rate limit', 'quota', 'free usage', 'insufficient')


def _secret(name: str, env: str) -> str | None:
    if os.environ.get(env):
        return os.environ[env]
    p = SECRETS / name
    return p.read_text().strip() if p.exists() else None


def entries(flt: str = '') -> list[dict]:
    sys.path.insert(0, str(ROOT))
    from catalog import CATALOG
    want = [f for f in flt.split(',') if f] or ['']
    out = []
    for e in CATALOG:
        key = e.get('asset') or e['gri']
        if (ROOT / 'robots' / key / 'manifest.json').exists() and any(key == f[1:] if f.startswith('=') else f in key for f in want):
            out.append({**e, 'key': key})
    return out


def _packet(e: dict) -> str:
    from .evidence import build, packet_renders_valid
    t = time.time()
    try:
        build(e)
        if not packet_renders_valid(ROOT / 'review' / e['key']):
            return f"{e['key']} FAILED packet not ready: mandatory renders missing or invalid"
        return f"{e['key']} ok {round(time.time() - t)}"
    except Exception as x:  # noqa: BLE001 - one broken package must not stop the batch
        return f"{e['key']} FAILED {type(x).__name__}: {x}"


def fresh(key: str) -> bool:
    """Evidence packet newer than the built model (rebuilds invalidate it)."""
    d, glb = ROOT / 'review' / key, ROOT / 'robots' / key / 'model.glb'
    if not ((d / 'sheet.png').exists() and (d / 'facts.json').exists()):
        return False
    from . import evidence
    if not evidence.packet_renders_valid(d):
        return False
    made_for = json.loads((d / 'facts.json').read_text()).get('model_version')
    if made_for:  # same GLB bytes and metadata -> the packet still describes this model
        return made_for == state.version(key)
    return (d / 'sheet.png').stat().st_mtime > glb.stat().st_mtime


def packets(flt: str = '', jobs: int = 1, force: bool = False) -> None:
    todo = [e for e in entries(flt) if force or not fresh(e['key'])]
    if jobs <= 1:
        for e in todo:
            print(_packet(e), flush=True)
        return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(jobs) as ex:
        for line in ex.map(_packet, todo):
            print(line, flush=True)


def _refs_newer(key: str) -> bool:
    d = ROOT / 'review' / key
    recs = sorted((d / 'reviews').glob('visual-*.json'), key=lambda p: int(p.stem.split('-')[-1]))
    return (d / 'refs.json').exists() and bool(recs) and (d / 'refs.json').stat().st_mtime > recs[-1].stat().st_mtime


def _listing_changed(key: str, prev: dict) -> bool:
    """The evidence review compared an older GRI listing. Reviews made before fingerprints existed count
    as current when they passed; a failed or uncertain one is redone when facts.json is newer."""
    from . import evidence
    facts = ROOT / 'review' / key / 'facts.json'
    sha = evidence.listing_sha(json.loads(facts.read_text()))
    if prev.get('listing_sha'):
        return prev['listing_sha'] != sha
    if prev['result'].get('verdict') == 'pass':
        return False
    return facts.stat().st_mtime > calendar.timegm(time.strptime(prev['started'], '%Y-%m-%dT%H:%M:%SZ'))


def facts(flt: str = '') -> None:
    """Reload GRI listing data and specs into the evidence packets (after data corrections)."""
    from . import evidence
    for e in entries(flt):
        if fresh(e['key']) and evidence.refresh_specs(e):
            print(f"{e['key']}: GRI listing data changed", flush=True)


def review(role: str, flt: str = '', model: str | None = None, max_n: int = 10_000, retry_uncertain: bool = False,
           redo: bool = False) -> None:
    fn = reviewers.visual if role == 'visual' else reviewers.evidence
    n = 0
    for e in entries(flt):
        key = e['key']
        if not fresh(key):
            print(f'{key}: evidence packet missing or older than the model', flush=True)
            continue
        v = state.version(key)
        prev = gates.latest(key, role, v, gates.basis_of(key) if role == 'evidence' else None)
        if prev and role == 'visual' and prev['result'].get('verdict') != 'pass' and _refs_newer(key):
            prev = None  # new reference images since that review: look again
        if prev and role == 'evidence' and _listing_changed(key, prev):
            prev = None  # GRI listing or specs corrected since that review: check again
        if redo:
            prev = None  # explicit request (e.g. after a criterion was reworded): review again
        if prev and not (retry_uncertain and prev['result'].get('verdict') == 'uncertain' and prev['model'] != (model or reviewers.MODELS[role][0])):
            continue
        if n >= max_n:
            break
        n += 1
        try:
            rec = fn(key, model)
        except Exception as e:  # noqa: BLE001 - one broken review must not stop the batch
            print(f'{key}: ERROR {type(e).__name__}: {str(e)[:200]}', flush=True)
            continue
        r = rec['result'] or {}
        bad = [f"{c}={x.get('result')}" for c, x in (r.get('criteria') or {}).items() if x.get('result') != 'pass']
        print(f"{key}: {r.get('verdict', 'NO RESULT')} {rec['seconds']}s {rec['model']} tools={len(rec['tools_used'])} "
              f"{' '.join(bad)} {'; '.join(rec['errors'])[:200]}", flush=True)
        if any(w in ' '.join(rec['errors']).lower() for w in LIMIT_WORDS):
            print('reviewer quota reached: stopping this batch (items stay awaiting_review)', flush=True)
            return


def _robot(slug: str) -> dict | None:
    rows = state.rest('GET', f'robots?select=id,status&slug=eq.{slug}')
    return rows[0] if rows else None


def _robot_id(slug: str) -> str | None:
    r = _robot(slug)
    return r['id'] if r else None


def stage_version(key: str, v: str, robot_id: str) -> None:
    """Upload this exact version as immutable files and record it (idempotent)."""
    from ..publish import db_meta, upload
    from . import front
    staged = state.rest('GET', f'asset_versions?select=id,meta&key=eq.{key}&version=eq.{v}')
    if staged:
        meta = staged[0]['meta'] or {}
        if not meta.get('front_url') and meta.get('origin') != 'photo-illustration':
            front.attach(key, v, meta)
            state.rest('PATCH', f"asset_versions?id=eq.{staged[0]['id']}", {'meta': meta})
        return
    d = ROOT / 'robots' / key
    m = json.loads((d / 'manifest.json').read_text())
    meta = db_meta(m)
    url = upload(f'models/{key}--{v}.glb', (d / 'model.glb').read_bytes(), 'model/gltf-binary').split('?')[0]
    # the reviewed perspective render of this exact file doubles as the static fallback image
    pv = next((p for p in (ROOT / 'review' / key / 'preview-still.png', ROOT / 'review' / key / 'renders' / 'perspective.png', d / 'preview.png') if p.exists()), None)
    if pv:
        meta['preview_url'] = upload(f'models/previews/{key}--{v}.png', pv.read_bytes(), 'image/png').split('?')[0]
    # the line-up front image belongs to the version too: publishing or rolling back brings its own
    if meta.get('origin') != 'photo-illustration':
        front.attach(key, v, meta)
    state.upsert('asset_versions', [{'key': key, 'robot_id': robot_id, 'version': v, 'glb_url': url, 'meta': meta,
                                     'source': m['source'], 'source_url': m['source_url'], 'license': m['license']}], 'key,version')


def _request(method: str, url: str, body: dict | None = None, headers: dict | None = None):
    h = {k: v for k, v in (headers or {}).items() if k.lower() != 'x-gri-bypass'}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h['content-type'] = 'application/json'
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    target = urllib.parse.urlsplit(url)
    if target.scheme == 'https' and target.netloc == 'globalrobotindex.com':
        bypass = _secret('gri-fw-bypass', 'GRI_FW_BYPASS')
        if bypass:
            req.add_unredirected_header('X-gri-bypass', bypass)
    return req


def _http(method: str, url: str, body: dict | None = None, headers: dict | None = None, timeout: int = 60):
    req = _request(method, url, body, headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as x:
        return x.code, x.read()


def service(site: str, key: str, action: str, version: str | None = None, reason: str | None = None,
            refresh: bool = True) -> dict:
    tok = _secret('gri-publish-token', 'GRI_PUBLISH_TOKEN')
    if not tok:
        return {'ok': False, 'message': 'GRI_PUBLISH_TOKEN missing'}
    code, raw = _http('POST', f'{site}/api/models/publish', {'key': key, 'action': action, 'version': version,
                                                             'reason': reason, 'actor': 'review.run',
                                                             'refresh': refresh},
                      {'authorization': f'Bearer {tok}'})
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {'ok': False, 'message': f'HTTP {code}'}


BATCH = 8          # publications per site refresh
SETTLE = 90        # seconds between batches, so page regeneration never piles up on the database


def healthy(site: str) -> str | None:
    """None when the site answers fast enough to take more work; else the problem (circuit breaker).

    Measures the time to the response headers (server work), not the download: a 0.5 MB page
    over a slow office connection must not stop publication while the server answers in 1 s."""
    for path in ('/en', '/en/robots/unitree-g1'):
        t = time.time()
        try:
            with urllib.request.urlopen(_request('GET', f'{site}{path}'), timeout=25) as r:
                code, wait = r.status, time.time() - t
                r.read()
        except urllib.error.HTTPError as x:
            return f'{path}: HTTP {x.code}'
        except Exception as x:  # timeout, reset
            return f'{path}: {type(x).__name__}'
        if code != 200:
            return f'{path}: HTTP {code}'
        if wait > 8:
            return f'{path}: slow ({wait:.0f} s to first byte)'
    return None


def smoke(site: str, key: str, slug: str, v: str) -> str | None:
    """None when the live robot page serves this version and the GLB downloads; else the problem."""
    want = f'/models/{key}--{v}.glb'
    err = 'not checked'
    for _ in range(6):
        try:
            code, raw = _http('GET', f'{site}/en/robots/{slug}?smoke={v}')
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as x:
            err = f'{type(x).__name__}: {x}'
            time.sleep(10)
            continue
        body = raw.decode(errors='replace')
        if code != 200:
            err = f'robot page HTTP {code}'
        elif key == slug and want not in body:
            err = 'robot page does not serve the new version yet'
        elif 'id="model3d"' not in body and key == slug:
            err = 'crawlable model section missing'
        else:
            try:
                code, raw = _http('GET', f'{site}{want}', timeout=120)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as x:
                err = f'{type(x).__name__}: {x}'
                time.sleep(10)
                continue
            local = (ROOT / 'robots' / key / 'model.glb').stat().st_size
            if code != 200:
                err = f'GLB HTTP {code}'
            elif len(raw) != local:
                err = f'GLB size {len(raw)} != {local}'
            else:
                err = _release_files(key, v)
                if not err:
                    return None
        time.sleep(10)
    return err


def _release_files(key: str, v: str) -> str | None:
    """The still image (no-WebGL fallback) and the line-up front image of this version must load too."""
    rows = state.rest('GET', f'asset_versions?select=meta&key=eq.{key}&version=eq.{v}')
    meta = (rows[0]['meta'] if rows else None) or {}
    required = ('preview_url',) if meta.get('origin') == 'photo-illustration' else ('preview_url', 'front_url')
    for k in required:
        if not meta.get(k):
            return f'{k} missing'
        try:
            code, _ = _http('GET', meta[k], timeout=60)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as x:
            return f'{k} {type(x).__name__}: {x}'
        if code != 200:
            return f'{k} HTTP {code}'
    return None


def _autopublish() -> dict:
    rows = state.rest('GET', 'app_settings?select=value&key=eq.autopublish')
    return rows[0]['value'] if rows else {'enabled': False}


def decide(flt: str = '', do_publish: bool = False, site: str = SITE) -> None:
    """Gates -> stage for every package. With --publish, eligible versions go live in batches of BATCH:
    publish without refreshing, refresh the site once, wait, smoke-test each, roll back failures.
    Publishing stops when the site is slow or failing (checked before every batch)."""
    cfg = _autopublish()
    done = state.rest('GET', "asset_events?select=key&to_stage=eq.published&actor=like.pipeline*")
    canary_left = max(0, int(cfg.get('canary', 5)) - len({r['key'] for r in done}))
    budget = canary_left if canary_left else int(cfg.get('max_per_run', 100))
    batch: list[tuple[str, str, str]] = []
    ctx = {'site': site, 'cfg': cfg, 'budget': budget, 'publish': do_publish, 'batch': batch}
    if do_publish and (problem := healthy(site)):
        print(f'site not healthy ({problem}): deciding without publishing', flush=True)
        ctx['publish'] = False
    for e in entries(flt):
        try:
            _decide_one(e, ctx)
        except Exception as ex:  # one failing key (network, DB timeout) must not stop the batch
            print(f"{e['key']}: ERROR {type(ex).__name__}: {str(ex)[:200]}", flush=True)
        if len(batch) >= BATCH or (batch and ctx['budget'] <= 0):
            _flush(ctx)
        if ctx['publish'] and canary_left and ctx['budget'] <= 0:
            print('canary batch done: check the smoke results, then run again for the rest', flush=True)
            ctx['publish'] = False
    if batch:
        _flush(ctx)
    if not flt and ctx['publish']:
        # A model that went live may be shown by a configurator: check those again.
        from .config import recheck
        recheck(True)


def _flush(ctx: dict) -> None:
    """Refresh the site once for the batch, then smoke-test every model in it."""
    site, batch = ctx['site'], ctx['batch']
    service(site, 'site', 'refresh')
    time.sleep(20)
    for key, slug, v in batch:
        try:
            problem = smoke(site, key, slug, v)
        except Exception as ex:  # safety net: a smoke hiccup never crashes the whole batch
            problem = f'unexpected smoke error: {type(ex).__name__}: {ex}'
        if problem:
            rb = service(site, key, 'rollback', reason=f'smoke test failed: {problem}')
            print(f'{key}: SMOKE FAILED ({problem}) -> {rb.get("message")}', flush=True)
        else:
            print(f'{key}: smoke ok', flush=True)
    batch.clear()
    if ctx['publish']:
        time.sleep(SETTLE)
        if problem := healthy(site):
            print(f'site not healthy ({problem}): publishing stopped for this run', flush=True)
            ctx['publish'] = False


def _decide_one(e: dict, ctx: dict) -> None:
    key, slug = e['key'], e['gri']
    v = state.version(key)
    robot = _robot(slug)
    if not robot:
        print(f'{key}: robot not in GRI', flush=True)
        return
    rid = robot['id']
    kind = 'assembly' if e.get('asset') else 'model'
    g, stage, reason = gates.evaluate(key, v)
    cur = state.get(key) or {}
    if cur.get('stage') == 'published' and cur.get('version') == v:
        print(f'{key}: live ({v})', flush=True)
        return
    attempts = int(cur.get('attempts') or 0)
    if stage == 'corrections_required':
        if cur.get('version') != v or cur.get('stage') != 'corrections_required':
            attempts += 1
        if attempts >= MAX_ATTEMPTS:
            reason = f'quarantined after {attempts} failed reviews: {reason}'
    state.transition(key, kind, rid, stage, version=v, gates=g, reason=reason, attempts=attempts,
                     evidence={'reviews': [r['model'] for r in (gates.latest(key, 'visual', v), gates.latest(key, 'evidence', v, gates.basis_of(key))) if r]})
    line = f"{key}: {stage} {''.join(k if x['pass'] else ('?' if x['pass'] is None else '-') for k, x in g.items())}"
    if stage == 'ready_to_publish':
        stage_version(key, v, rid)
        if ctx['publish'] and robot.get('status') != 'published':
            # the model is ready, but its robot page is not public yet: publish when the listing is
            line += f" (kept: robot listing is '{robot.get('status')}', not published)"
        elif ctx['publish'] and ctx['cfg'].get('enabled') and ctx['budget'] > 0:
            r = service(ctx['site'], key, 'publish', v, refresh=False)
            line += f" -> {r.get('message')}"
            if r.get('ok') and r.get('changed', True):
                ctx['budget'] -= 1
                ctx['batch'].append((key, slug, v))
    print(line, flush=True)


def status() -> None:
    rows = state.rest('GET', 'asset_states?select=key,stage,attempts,reason&order=key')
    by: dict[str, list] = {}
    for r in rows:
        by.setdefault(r['stage'], []).append(r)
    for s, rs in sorted(by.items()):
        print(f'{s}: {len(rs)}')
        if s not in ('published', 'ready_to_publish'):
            for r in rs:
                print(f"   {r['key']}: {(r['reason'] or '')[:160]}")


def main(argv: list[str]) -> None:
    if not argv:
        print(__doc__)
        return
    cmd, rest_ = argv[0], argv[1:]
    pos = [a for i, a in enumerate(rest_) if not a.startswith('--') and (i == 0 or rest_[i - 1] not in ('--model', '--max', '--site', '--jobs'))]
    flt = pos[0] if pos else ''

    def opt(name, default=None):
        return rest_[rest_.index(name) + 1] if name in rest_ else default
    if cmd == 'packets':
        packets(flt, int(opt('--jobs', 1)), '--force' in rest_)
    elif cmd == 'refs':
        from .evidence import refresh_refs
        for e in entries(flt):
            if fresh(e['key']):
                try:
                    print(e['key'], ' '.join(r['kind'] for r in refresh_refs(e)) or 'none', flush=True)
                except Exception as x:  # noqa: BLE001
                    print(e['key'], 'FAILED', type(x).__name__, x, flush=True)
    elif cmd == 'facts':
        facts(flt)
    elif cmd in ('visual', 'evidence'):
        review(cmd, flt, opt('--model'), int(opt('--max', 10_000)), '--retry-uncertain' in rest_, '--redo' in rest_)
    elif cmd == 'decide':
        decide(flt, '--publish' in rest_, opt('--site', SITE))
    elif cmd == 'status':
        status()
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
