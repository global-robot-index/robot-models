"""Independent check of GRI listing photos (approved by Julien, 2 Dec 2026).

    python -m gri_models.review.photos candidates
    python -m gri_models.review.photos packets [filter] [--jobs N]
    python -m gri_models.review.photos review [filter] [--model M] [--max N] [--second]
    python -m gri_models.review.photos decide [filter] [--apply]
    python -m gri_models.review.photos status

Many listing photos were cut out of pictures on pages that do not name the model (home pages,
series pages, resellers), so some show another product. For each such listing a packet
(review/photos/<slug>/) holds the photo as shown, the original picture it was cut from, and
reference images collected without the production agent's choice: the maker's own pages for the
model, GRI's media library, video thumbnails and Wikimedia Commons (see references.py).

A sandboxed reviewer (same rules as the 3D reviews: the packet folder plus web pages, nothing else)
answers three questions: is it a product photo, is it the right kind of robot, is it this product.
A photo is removed only when two reviewers of different model families both fail it; the reason is
recorded in robots.image_meta.qa (same convention as the image pipeline: image_url cleared,
rejected_url kept). Passes and open questions are recorded in image_meta.photo_review, so the next
run skips them until the photo changes.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from ..sources.gri_db import rest
from . import references, reviewers

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / 'review' / 'photos'
LIST = HOME / 'candidates.json'
SECOND = 'ollama/qwen3.6:35b-mlx'  # larger local vision model; the 8B one hung on the shared GPU (2 Dec 2026)

CRITERIA = {
    'product_photo': ('The listing photo shows a robot product as its subject: not a logo, text banner, diagram, '
                      'screenshot, building, person-only scene or an unrelated object. A picture of several different '
                      'robots fails unless this robot is clearly the one shown.'),
    'category': 'What is shown is the kind of product the listing describes (an arm for an arm, a gripper for a gripper, a quadruped for a quadruped...).',
    'identity': ("The product shown is this maker's model (or its own family when sister models differ only in size, which "
                 'photos cannot tell apart). Fail when the photo shows another product of this maker or another maker\'s '
                 'product. Uncertain when no reference or maker page lets you decide.'),
}


def _domain(url: str) -> str:
    host = urllib.parse.urlparse(url or '').netloc.lower().removeprefix('www.')
    parts = host.split('.')
    return '.'.join(parts[-3:] if len(parts) > 2 and parts[-2] in ('com', 'co', 'org', 'net') else parts[-2:])


def version_of(robot: dict) -> str:
    return hashlib.sha256((robot.get('image_url') or '').encode()).hexdigest()[:12]


def page_names_model(robot: dict) -> bool:
    maker = set(references.tokens(' '.join(filter(None, [(robot.get('companies') or {}).get(k) for k in ('name_en', 'short_name')]))))
    toks = [t for t in references.tokens(robot.get('name_en') or '') if t not in maker and (re.search(r'\d', t) or len(t) >= 5)]
    path = urllib.parse.unquote(urllib.parse.urlparse(robot.get('image_source_url') or '').path).lower()
    return bool(toks) and any(t in path for t in toks)


def candidates() -> list[dict]:
    """Published listings whose photo comes from a page that does not name the model, or from a site
    that is not the maker's; skips photos already reviewed (same image) and photos the maker supplied."""
    rows = rest('GET', 'robots?select=id,slug,name_en,category_slug,image_url,image_source_url,image_meta,image_credit,'
                       'companies(name_en,short_name,website,website_zh)&status=eq.published&image_url=not.is.null&order=slug&limit=5000')
    out = []
    for r in rows:
        meta = r.get('image_meta') or {}
        if meta.get('original') or (meta.get('photo_review') or {}).get('version') == version_of(r):
            continue
        co = r.get('companies') or {}
        sites = {_domain(co.get('website') or ''), _domain(co.get('website_zh') or '')} - {''}
        on_site = _domain(r.get('image_source_url') or '') in sites
        if page_names_model(r) and on_site:
            continue
        out.append({'slug': r['slug'], 'why': ('page does not name the model' if not page_names_model(r) else '')
                    + ('' if on_site else ('; ' if not page_names_model(r) else '') + 'page is not on the maker\'s site')})
    HOME.mkdir(parents=True, exist_ok=True)
    LIST.write_text(json.dumps(out, indent=1) + '\n')
    print(f'{len(out)} listing photos to check (of {len(rows)} published listings with a photo) -> {LIST.relative_to(ROOT)}')
    return out


def _robot(slug: str) -> dict:
    r = rest('GET', f'robots?select=id,slug,name_en,category_slug,image_url,image_source_url,image_meta,'
                    f'companies(name_en,short_name,website,website_zh)&slug=eq.{slug}')
    return r[0]


def _specs(robot_id: str) -> dict:
    from ..sources.figures import as_specs
    rows = as_specs(robot_id)
    out = {}
    for s in rows:
        v = s.get('value_text') or (f"{s['value_num']}" + (f"-{s['value_max']}" if s.get('value_max') else '') if s.get('value_num') is not None else None)
        if v is not None:
            out[s['field_key']] = f"{v} {s.get('unit') or ''}".strip()
    return dict(list(out.items())[:25])


def packet(slug: str) -> str:
    r = _robot(slug)
    out = HOME / slug
    out.mkdir(parents=True, exist_ok=True)
    for f in ('listing.jpg', 'source.jpg'):
        (out / f).unlink(missing_ok=True)
    meta = r.get('image_meta') or {}
    im = references._image(references._get(r['image_url'], 60))
    if not im:
        return f'{slug}: listing photo could not be read'
    im.thumbnail((1000, 1000))
    im.save(out / 'listing.jpg', quality=90)
    src = meta.get('source_image')
    if src and src != r['image_url']:
        try:
            s = references._image(references._get(src, 60))
            if s:
                s.thumbnail((1000, 1000))
                s.save(out / 'source.jpg', quality=90)
        except Exception:  # noqa: BLE001 - the original may be gone; the cut-out is what visitors see
            pass
    # references without the listing photo or its page: those are what is being checked
    refs = references.collect({}, {**r, 'image_url': None, 'image_source_url': None}, out, max_maker=3)
    co = r.get('companies') or {}
    facts = {
        'listing': {'slug': slug, 'name': r['name_en'], 'maker': co.get('name_en'), 'maker_website': co.get('website'),
                    'category': r['category_slug'], 'page': f'https://globalrobotindex.com/en/robots/{slug}',
                    'specs': _specs(r['id'])},
        'listing_photo': {'file': 'listing.jpg', 'original_file': 'source.jpg' if (out / 'source.jpg').exists() else None,
                          'shown_url': r['image_url'], 'taken_from_page': r.get('image_source_url'),
                          'original_image_url': src, 'page_names_model': page_names_model(r)},
        'references': refs,
        'version': version_of(r),
    }
    (out / 'photo.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False) + '\n')
    return f"{slug}: ok, {len(refs)} reference(s) {' '.join(x['kind'] for x in refs)}"


def prompt(f: dict) -> str:
    L, P = f['listing'], f['listing_photo']
    refs = '\n'.join(f"- {x['file']}: {x['kind']}, from {x['page'] or x['image_url']}. {x['note']}" for x in f['references']) or '- none were found'
    return f"""You check one photo on Global Robot Index (GRI), an independent robot directory. You work only with the files in this folder and web pages.

Robot: {L['maker']} {L['name']} (GRI category: {L['category']}). Maker website: {L['maker_website']}. Listing specs are in ./photo.json.
The listing photo is ./listing.jpg (the cut-out shown on the site){'; ./source.jpg is the original picture it was cut from' if P['original_file'] else ''}. It was taken from {P['taken_from_page']}{'' if P['page_names_model'] else ', a page whose address does not name this model'}.

Reference images collected independently of that photo (open each one yourself; they can show other variants or other robots, so read the note):
{refs}

You may use webfetch on the maker's website to learn which products the maker sells and how this one is described (the fetch tool returns text, not images). Judge only what you can see and verify. Colour, background, accessories or a different pose are fine.

Criteria:
{reviewers._criteria(CRITERIA)}

The verdict is "fail" if any criterion fails, "pass" if all pass, otherwise "uncertain". Name the product you believe the photo shows in the summary when it is not this one.
Reply with exactly one JSON object and nothing after it:
{reviewers._schema(CRITERIA)}"""


def review_one(slug: str, model: str | None = None) -> dict:
    out = HOME / slug
    f = json.loads((out / 'photo.json').read_text())
    files = [out / 'listing.jpg'] + ([out / 'source.jpg'] if (out / 'source.jpg').exists() else []) + \
            [out / x['file'] for x in f['references'] if (out / x['file']).exists()]
    return reviewers.run('photo', f'photo-{slug}', prompt(f), files, model or reviewers.MODELS['visual'][0],
                         timeout=900, version=f['version'], folder=out)


def local_review(slug: str, model: str = SECOND, timeout: int = 900) -> dict:
    """Second opinion from a local vision model, called directly (no tools, no web): it sees the
    listing photo, the original picture and the references with their notes, and answers the same
    three questions. Used only to confirm or overrule a failed photo, so it never removes one alone."""
    import base64
    import time
    import urllib.request
    from PIL import Image
    out = HOME / slug
    f = json.loads((out / 'photo.json').read_text())
    files = [('listing photo (cut-out shown on the site)', out / 'listing.jpg')]
    if (out / 'source.jpg').exists():
        files.append(('original picture the listing photo was cut from', out / 'source.jpg'))
    files += [(f"reference {x['file']} ({x['kind']}): {x['note']}", out / x['file']) for x in f['references'] if (out / x['file']).exists()][:5]
    imgs = []
    for _, p in files:
        im = Image.open(p).convert('RGB')
        im.thumbnail((768, 768))
        buf = __import__('io').BytesIO()
        im.save(buf, format='JPEG', quality=85)
        imgs.append(base64.b64encode(buf.getvalue()).decode())
    L, P = f['listing'], f['listing_photo']
    specs = ', '.join(f'{k} {v}' for k, v in list(L['specs'].items())[:12]) or 'none'
    text = (f"You check one photo on an independent robot directory. Robot: {L['maker']} {L['name']} (category {L['category']}). "
            f"Listing specs: {specs}.\n"
            f"The photo was taken from {P['taken_from_page']}"
            f"{'' if P['page_names_model'] else ', a page whose address does not name this model, so it may show another product'}.\n"
            'The images, in order: ' + '; '.join(f'image {i + 1}: {d}' for i, (d, _) in enumerate(files)) + '.\n'
            'References can show other variants or other robots; read their descriptions. Colour, background, accessories or pose do not matter.\n'
            'Look at image 1 first and describe it plainly: what kind of product it is (arm, gripper, humanoid, mobile robot, '
            'a whole work cell or machine with a robot inside...), how many robots, and any readable model name. A robot inside '
            'a cell, machine or workstation counts as this product only if the robot itself is this model; a different kind of '
            'robot (for example a collaborative arm instead of a heavy industrial arm) fails identity.\n'
            'Start the "summary" with that description of image 1, then give your judgement.\n'
            f'Criteria:\n{reviewers._criteria(CRITERIA)}\n'
            'The verdict is "fail" if any criterion fails, "pass" if all pass, otherwise "uncertain".\n'
            f'Reply with exactly one JSON object: {reviewers._schema(CRITERIA)}')
    body = {'model': model.split('/', 1)[1], 'stream': False, 'format': 'json', 'options': {'temperature': 0},
            'messages': [{'role': 'user', 'content': text, 'images': imgs}]}
    t0 = time.time()
    err, result, raw = [], None, ''
    try:
        req = urllib.request.Request('http://localhost:11434/api/chat', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json'})
        raw = json.loads(urllib.request.urlopen(req, timeout=timeout).read())['message']['content']
        result = reviewers._parse([raw])
    except Exception as e:  # noqa: BLE001 - busy GPU or model not loaded: no record counts
        err.append(f'{type(e).__name__}: {e}')
    rec = {'role': 'photo', 'protocol': reviewers.PROTOCOL, 'version': f['version'], 'model': model,
           'family': model.split('/')[1].split('-')[0].split(':')[0], 'session': None, 'direct': True,
           'started': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t0)), 'seconds': round(time.time() - t0),
           'tools_used': [], 'errors': err, 'result': result, 'raw': raw[-4000:]}
    if result is not None and not isinstance(result.get('criteria'), dict):
        rec['invalid'] = 'answer has no criteria object (not the required JSON shape)'
    d = out / 'reviews'
    d.mkdir(exist_ok=True)
    n = len(list(d.glob('photo-*.json'))) + 1
    (d / f'photo-{n}.json').write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    return rec


def records(slug: str, version: str) -> list[dict]:
    d = HOME / slug / 'reviews'
    recs = [json.loads(p.read_text()) for p in sorted(d.glob('photo-*.json'))] if d.exists() else []
    return [r for r in recs if r.get('version') == version and not r.get('invalid') and r.get('result')]


def outcome(slug: str) -> tuple[str, list[dict]]:
    """reject | keep | uncertain | second (one family failed it, the other has not looked) | open"""
    f = json.loads((HOME / slug / 'photo.json').read_text())
    recs = records(slug, f['version'])
    latest: dict[str, dict] = {}
    for r in recs:
        latest[r['family']] = r
    if not latest:
        return 'open', []
    verdicts = {fam: r['result'].get('verdict') for fam, r in latest.items()}
    fails = [fam for fam, v in verdicts.items() if v == 'fail']
    if len(fails) >= 2:
        return 'reject', list(latest.values())
    if fails:
        if len(latest) < 2:
            return 'second', list(latest.values())
        return ('keep' if 'pass' in verdicts.values() else 'uncertain'), list(latest.values())
    if any(v == 'pass' for v in verdicts.values()):
        return 'keep', list(latest.values())
    return 'uncertain', list(latest.values())


def _slugs(flt: str | None) -> list[str]:
    todo = [c['slug'] for c in json.loads(LIST.read_text())] if LIST.exists() else []
    if not flt:
        return todo
    keys = [k for k in flt.split(',') if k]
    return [s for s in todo if any((s == k[1:]) if k.startswith('=') else (k in s) for k in keys)]


def why(recs: list[dict]) -> str:
    parts = []
    for r in recs:
        res = r['result']
        bad = [f"{k}: {(v or {}).get('note', '')}" for k, v in (res.get('criteria') or {}).items() if (v or {}).get('result') == 'fail']
        parts.append(f"{r['model']}: {res.get('summary', '')} ({'; '.join(bad)[:400]})")
    return ' | '.join(parts)


def decide(flt: str | None, apply: bool) -> None:
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    counts: dict[str, int] = {}
    for slug in _slugs(flt):
        if not (HOME / slug / 'photo.json').exists():
            continue
        res, recs = outcome(slug)
        counts[res] = counts.get(res, 0) + 1
        if res in ('open', 'second'):
            continue
        r = _robot(slug)
        if version_of(r) != json.loads((HOME / slug / 'photo.json').read_text())['version']:
            print(f'{slug}: the photo changed since the review; skipped')
            continue
        meta = dict(r.get('image_meta') or {})
        review = {'result': res, 'version': version_of(r), 'at': now,
                  'reviewers': [{'model': x['model'], 'verdict': x['result'].get('verdict'), 'summary': x['result'].get('summary')} for x in recs]}
        if res == 'reject':
            print(f'{slug}: REMOVE photo: {why(recs)[:300]}')
            qa = dict(meta.get('qa') or {})
            qa.update({'pass': False, 'why': [f'wrong photo: {why(recs)[:900]} (independent photo check, {now[:10]})']})
            meta.update({'rejected_url': r['image_url'], 'qa': qa, 'photo_review': review})
            body = {'image_url': None, 'image_meta': meta}
        else:
            meta['photo_review'] = review
            body = {'image_meta': meta}
        if apply:
            rest('PATCH', f'robots?id=eq.{r["id"]}', body)
    print('outcomes:', counts, '' if apply else '(dry run: nothing written; add --apply)')


def status() -> None:
    counts: dict[str, int] = {}
    for slug in _slugs(None):
        res = outcome(slug)[0] if (HOME / slug / 'photo.json').exists() else 'no packet'
        counts[res] = counts.get(res, 0) + 1
    print(counts)


def main(argv: list[str]) -> None:
    cmd = argv[0] if argv else 'status'
    flt = next((a for a in argv[1:] if not a.startswith('--') and not argv[argv.index(a) - 1] in ('--jobs', '--model', '--max')), None)
    opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d  # noqa: E731
    if cmd == 'candidates':
        candidates()
    elif cmd == 'packets':
        todo = [s for s in _slugs(flt) if '--force' in argv or not (HOME / s / 'photo.json').exists()]
        with ThreadPoolExecutor(int(opt('--jobs', 6))) as ex:
            for line in ex.map(lambda s: _safe(packet, s), todo):
                print(line, flush=True)
    elif cmd == 'review':
        model = opt('--model')
        second = '--second' in argv
        n, cap = 0, int(opt('--max', 10_000))
        for slug in _slugs(flt):
            if not (HOME / slug / 'photo.json').exists() or n >= cap:
                continue
            res, recs = outcome(slug)
            m = model or (SECOND if second else reviewers.MODELS['visual'][0])
            fam = m.split('/')[1].split('-')[0].split(':')[0]
            if (second and res != 'second') or any(r['family'] == fam for r in recs):
                continue
            rec = local_review(slug, m) if m.startswith('ollama/') else review_one(slug, m)
            v = (rec.get('result') or {}).get('verdict', 'NO RESULT')
            print(f"{slug}: {v} {rec['seconds']}s {m} {rec.get('invalid') or ''} {(rec.get('result') or {}).get('summary', '')[:160]}", flush=True)
            n += 1
            if any(w in ' '.join(rec.get('errors') or []).lower() for w in ('quota', 'usage limit', 'rate limit')):
                print('stopped: reviewer quota')
                break
    elif cmd == 'decide':
        decide(flt, '--apply' in argv)
    else:
        status()


def _safe(fn, slug: str) -> str:
    try:
        return fn(slug)
    except Exception as e:  # noqa: BLE001 - one bad page must not stop the batch
        return f'{slug}: FAILED {type(e).__name__}: {str(e)[:120]}'


if __name__ == '__main__':
    main(sys.argv[1:])
