"""Reference images for the independent visual reviewer.

The reviewer compares our renders with pictures the production side did not make:
  photo     GRI's listing photo (cut-out from the maker's website)
  maker     images published on the maker's own product / spec pages (og:image and product <img>)
  media     photos in GRI's media library for this robot (robot_media, published)
  video     thumbnails of videos linked to the robot (official channels first)
  commons   Wikimedia Commons photos found by a plain "<maker> <model>" search
  upstream  the render that the model's authors ship with the source repository: same engineering
            model, so it checks the conversion, not the identity

Every file is listed in refs.json with the page it came from. Picking the right picture is left to
the reviewer: a maker page can show a different variant, so the kind and page are always stated.
CPU only (urllib + Pillow).
"""
from __future__ import annotations

import hashlib
import html
import http.cookiejar
import io
import json
import math
import os
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
from contextlib import closing
from pathlib import Path

import numpy as np
from PIL import Image

from ..sources.gri_db import rest

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) GRI-review/1'
SKIP = re.compile(r'logo|icon|login-menu|navigation[-_]bar|favicon|sprite|avatar|flag|qrcode|qr-code|wechat|weixin|badge|placeholder|pixel|/collect|fmt=gif|\.svg|\.gif', re.I)
MAX_SIDE = 1000
MAX_PDF_BYTES = 50 * 1024 * 1024
MAX_PDF_PAGES = 2000
MAX_PDF_PAGE_POINTS = 14400
# Some maker sites (ESTUN) set a cookie and redirect to the same address; without a cookie jar
# urllib follows that redirect until it gives up.
_OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def _get(url: str, timeout: int = 20, max_bytes: int | None = None, *, linked_from: str = '') -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en,zh;q=0.8'})
    if linked_from:
        # Some makers serve technical drawings only when following the product
        # page's download button. Verify the link and send just its public origin.
        page = urllib.parse.urlsplit(linked_from)
        if (page.scheme != 'https' or not page.hostname or page.username is not None
                or not url.startswith('https://')):
            raise ValueError('expected a public HTTPS drawing and source page')
        doc = _get(linked_from, max_bytes=4_000_000).decode('utf-8', 'replace')
        if url not in re.findall(r'''["'](https://[^"']+)["']''', html.unescape(doc)):
            raise ValueError('drawing is not linked by its source page')
        req.add_unredirected_header('Referer', f'https://{page.netloc}/')
    with _OPENER.open(req, timeout=timeout) as response:
        data = response.read(max_bytes + 1) if max_bytes is not None else response.read()
    if max_bytes is not None and len(data) > max_bytes:
        raise ValueError('PDF exceeds download limit')
    return data


def _image(data: bytes) -> Image.Image | None:
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return im.convert('RGB')


def two_tone(im: Image.Image) -> bool:
    """QR codes, barcodes and plain text images: (almost) every pixel is one of two colours."""
    q = np.asarray(im.convert('RGB').resize((256, 256), Image.NEAREST), dtype=np.int32) // 16
    _, counts = np.unique(q[..., 0] * 256 + q[..., 1] * 16 + q[..., 2], return_counts=True)
    counts = np.sort(counts)[::-1]
    return len(counts) <= 8 and counts[:2].sum() >= 0.995 * counts.sum()


def _ok(im: Image.Image | None) -> bool:
    return bool(im) and min(im.size) >= 280 and 0.3 <= im.width / im.height <= 3.5 and not two_tone(im)


def _pdf_url(url: str, page: int, index: int = 0, full_page: bool = False) -> str:
    return f'{url}#page={page + 1}' + ('' if full_page else f'&image={index + 1}')


def _reference_ok(im: Image.Image | None, full_page: bool = False) -> bool:
    # Explicit full pages include monochrome vector diagrams and their legends.
    if full_page:
        return bool(im) and min(im.size) >= 280 and max(im.size) <= MAX_SIDE
    return _ok(im)


def pdf_image(url: str, page: int = 0, index: int = 0, *,
              full_page: bool = False, linked_from: str = '',
              pinned: tuple[Path, str] | None = None) -> tuple[Image.Image | None, str]:
    """Extract an embedded image by default, or explicitly rasterize the complete page.

    Page/image indices are zero-based; provenance fragments are one-based. Full-page
    rendering preserves vector diagrams and legends, bounded to MAX_SIDE pixels.
    """
    if type(page) is not int or page < 0:
        raise ValueError('PDF page must be a nonnegative zero-based integer')
    if pinned is not None:
        # Some public download buttons issue short-lived redirects only in a
        # browser. Keep the permanent link and the exact private review copy.
        packet, digest = pinned
        if (not re.fullmatch('[0-9a-f]{64}', digest) or not url.startswith('https://')
                or linked_from or not full_page):
            raise ValueError('expected a pinned HTTPS manual and full page')
        path = packet / 'sources' / f'{digest}.pdf'
        if path.resolve().parent != packet.resolve() / 'sources' or path.is_symlink() or not path.is_file():
            raise ValueError('missing PDF in the model’s review sources')
        with path.open('rb') as f:
            data = f.read(MAX_PDF_BYTES + 1)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError('review PDF does not match the pinned download')
    else:
        data = _get(url, 120, max_bytes=MAX_PDF_BYTES, **({'linked_from': linked_from} if linked_from else {}))
    if len(data) > MAX_PDF_BYTES:
        raise ValueError('PDF exceeds download limit')
    src = _pdf_url(url, page, index, full_page)
    if full_page:
        import pypdfium2 as pdfium
        with pdfium.PdfDocument(data) as doc:
            if not 0 < len(doc) <= MAX_PDF_PAGES or page >= len(doc):
                raise ValueError('PDF page out of bounds')
            with closing(doc[page]) as pdf_page:
                width, height = pdf_page.get_size()
                if not all(math.isfinite(n) and 0 < n <= MAX_PDF_PAGE_POINTS for n in (width, height)):
                    raise ValueError('PDF page dimensions out of bounds')
                # PDFium rounds pixel dimensions up. Avoid e.g. 1000.0000000000001
                # on fractional point widths without relaxing the output limit.
                scale = math.nextafter(MAX_SIDE / max(width, height), 0.0)
                with closing(pdf_page.render(scale=scale)) as bitmap:
                    # Detach from PDFium's buffer before closing page/document/bitmap.
                    im = bitmap.to_pil().convert('RGB').copy()
                if max(im.size) > MAX_SIDE or im.width * im.height > MAX_SIDE ** 2:
                    raise ValueError('PDF raster exceeds image limit')
                return im, src
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    if not 0 < len(reader.pages) <= MAX_PDF_PAGES or page >= len(reader.pages):
        raise ValueError('PDF page out of bounds')
    pic = reader.pages[page].images[index]
    buf = io.BytesIO()
    pic.image.save(buf, format='PNG')
    return _image(buf.getvalue()), src


def tokens(name: str) -> list[str]:
    """Distinctive pieces of the model name ('CR5AF' -> ['cr5af', 'cr5'], 'Lite3' -> ['lite3'])."""
    t = [w for w in re.split(r'[^a-z0-9]+', name.lower()) if len(w) >= 2]
    return t + [w.rstrip('abcdefghijklmnopqrstuvwxyz') for w in t if re.search(r'\d[a-z]+$', w)]


def other_model(page: str, toks: list[str]) -> str | None:
    """Model-like word in the page address that is not this robot ('ufactory-850' on an xArm 7 listing)."""
    path = urllib.parse.urlparse(page or '').path.lower()
    if not path.strip('/') or any(t in path for t in toks):
        return None
    last = path.rstrip('/').split('/')[-1]
    if re.fullmatch(r'\d+(\.\w+)?', last):
        return None  # a page number of the site's CMS ('/zxfzxl/347.html'), not a model name
    words = [w for w in re.split(r'[^a-z0-9]+', last) if re.search(r'\d', w) and len(w) <= 8]
    return words[0] if words else None


def _names_model(text: str, toks: list[str]) -> bool:
    """A reach such as 700 can be a separate token or part of R700, not part of a timestamp."""
    text = text.lower()
    return any((re.search(rf'(?<!\d){t}(?!\d)', text) if t.isdecimal() else t in text)
               for t in toks)


def page_images(page: str, toks: list[str]) -> list[tuple[int, str]]:
    """(score, absolute image url) candidates on one web page, best first."""
    try:
        doc = _get(page).decode('utf-8', 'replace')
    except Exception:
        return []
    found: dict[str, int] = {}
    for m in re.finditer(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*>', doc, re.I):
        u = re.search(r'content=["\']([^"\']+)', m.group(0))
        if u:
            found[u.group(1)] = max(found.get(u.group(1), 0), 3)
    for m in re.finditer(r'<img\b[^>]*>', doc, re.I):
        tag = m.group(0)
        srcs = re.findall(r'(?:data-src|data-original|src)=["\']([^"\']+)', tag)
        srcset = re.search(r'srcset=["\']([^"\']+)', tag)
        if srcset:
            srcs.append(srcset.group(1).split(',')[-1].strip().split(' ')[0])
        alt = (re.search(r'alt=["\']([^"\']*)', tag) or [None, ''])[1]
        for s in srcs:
            hay = (s + ' ' + alt).lower()
            score = 2 * _names_model(hay, toks)
            found[s] = max(found.get(s, 0), score)
    out = []
    for u, s in found.items():
        u = urllib.parse.urljoin(page, html.unescape(u.strip()))
        if u.startswith('http') and not SKIP.search(u):
            out.append((s, u))
    return sorted(out, key=lambda x: -x[0])


def commons(query: str, n: int = 2) -> list[tuple[str, str]]:
    """(image url, file page) from Wikimedia Commons for a plain text search."""
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
                                'gsrsearch': query, 'gsrlimit': 6, 'prop': 'imageinfo',
                                'iiprop': 'url|size|mime', 'iiurlwidth': MAX_SIDE})
    try:
        data = json.loads(_get('https://commons.wikimedia.org/w/api.php?' + q))
    except Exception:
        return []
    pages = sorted((data.get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    out = []
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]
        if ii.get('mime') in ('image/jpeg', 'image/png') and ii.get('thumburl'):
            out.append((ii['thumburl'], ii.get('descriptionurl', '')))
    return out[:n]


def upstream_renders(entry: dict) -> list[Path]:
    from ..sources.resolve import resolve
    # Local maker downloads share a staging directory with other models and
    # research images. Only the separately attributed references are evidence.
    if entry.get('access') == 'maker-cad' and entry['src'].startswith('file:'):
        return []
    try:
        res = resolve(entry['src'])
    except Exception:
        return []
    if entry.get('refs'):  # renders the authors keep elsewhere in the repository (catalog 'refs')
        return [res.repo_dir / r for r in entry['refs'] if res.repo_dir and (res.repo_dir / r).exists()]
    # ROS exporters put e.g. joint1.png beside joint1.dae. These are texture
    # atlases, not renders of the assembly. Explicit author references win above.
    meshes = {p.stem.casefold() for p in res.path.parent.iterdir() if p.suffix.lower() in ('.dae', '.obj')}
    pics = sorted(p for p in res.path.parent.glob('*.png')
                  if p.stem.casefold() not in meshes and p.stat().st_size > 20_000)
    same = [p for p in pics if p.stem.lower() in res.path.stem.lower() or res.path.stem.lower() in p.stem.lower()]
    return (same or pics)[:1]


def product_links(page: str, toks: list[str], n: int = 2, words: list[str] | None = None) -> list[str]:
    """Same-site links whose address names this model (a series page linking to the model's own page).
    With `words`, every word of the model name must appear in the address ('reachy-2' is not 'Reachy Mini')."""
    strong = [t for t in toks if re.search(r'\d', t) or len(t) >= 5]
    if not page or not strong:
        return []
    try:
        doc = _get(page).decode('utf-8', 'replace')
    except Exception:
        return []
    dom = urllib.parse.urlparse(page).netloc
    out: list[str] = []
    for h in re.findall(r'<a\b[^>]*href=["\']([^"\'#]+)', doc, re.I):
        u = urllib.parse.urljoin(page, html.unescape(h.strip()))
        pu = urllib.parse.urlparse(u)
        segs = [w for w in re.split(r'[^a-z0-9]+', pu.path.lower()) if w]
        if (pu.netloc == dom and u.rstrip('/') != page.rstrip('/') and u not in out and any(t in segs for t in strong)
                and all(w in segs for w in words or [])):
            out.append(u)
    return out[:n]


def maker_pages(robot: dict, extra: list[str] | None = None) -> list[str]:
    """Maker pages to take product images from: pages named in the catalog entry (`ref_pages`, the
    model's own page on the maker's site), the GRI photo page, spec source pages, one hop to the
    model's page, then the home page."""
    site = ((robot.get('companies') or {}).get('website') or '').lower()
    dom = urllib.parse.urlparse(site).netloc.removeprefix('www.')
    pages = list(extra or [])
    if robot.get('image_source_url') and robot['image_source_url'] not in pages:
        pages.append(robot['image_source_url'])
    if robot.get('id'):
        # the pages the confirmed figures were read from name exactly this model: most used first
        from collections import Counter
        read = Counter(r['source_url'] for r in rest('GET', f"claim_review_approved?select=source_url&robot_id=eq.{robot['id']}") or [] if r.get('source_url'))
        rows = [{'sources': {'url': u}} for u, _ in read.most_common()]
        rows += rest('GET', f"robot_specs?select=sources(url)&robot_id=eq.{robot['id']}&is_current=eq.true")
        for r in rows:
            u = (r.get('sources') or {}).get('url')
            if u and u not in pages and (not dom or dom in u.lower()) and not u.lower().endswith('.pdf'):
                pages.append(u)
    pages = pages[:3 + len(extra or [])]
    name = robot.get('name_en') or ''
    toks = tokens(name)
    # A one-letter or one-digit variant is significant in a product URL
    # (PiPER X vs PiPER). It must accompany a strong model token.
    words = [w for w in re.split(r'[^a-z0-9]+', name.lower()) if w]
    at = len(extra or [])  # pages named in the catalog stay first
    for pg in pages[:2] + ([site] if site else []):  # one hop: series/home page -> the model's own page
        pages[at:at] = [u for u in product_links(pg, toks, words=words) if u not in pages]
        if len(pages) >= 5:
            break
    if site and site not in pages:
        pages.append(site)  # last resort: the maker's home page
    return pages


def media(robot_id: str, keep, seen: set, n_img: int = 2, n_vid: int = 2) -> None:
    """GRI media library: published photos linked to the robot, and thumbnails of its videos
    (official channels first). Thumbnails can show other robots or people, so the note says so."""
    for r in rest('GET', f'robot_media?select=url,source_url,title,channel&robot_id=eq.{robot_id}&kind=eq.image'
                         f'&status=eq.published&order=relevance.desc&limit=6') or []:
        if n_img <= 0 or not r.get('url') or r['url'] in seen:
            continue
        seen.add(r['url'])
        try:
            im = _image(_get(r['url']))
        except Exception:
            continue
        if _ok(im):
            keep(im, 'media', r['url'], r.get('source_url') or '',
                 f"photo from GRI's media library ({r.get('channel') or 'source page'}); may show another variant")
            n_img -= 1
    for r in rest('GET', f'robot_media?select=external_id,url,title,channel,channel_official&robot_id=eq.{robot_id}'
                         f'&kind=eq.video&platform=eq.youtube&status=eq.published'
                         f'&order=channel_official.desc,relevance.desc&limit=6') or []:
        if n_vid <= 0 or not re.fullmatch(r'[\w-]{6,20}', r.get('external_id') or ''):
            continue
        for size in ('maxresdefault', 'hqdefault'):
            try:
                im = _image(_get(f"https://i.ytimg.com/vi/{r['external_id']}/{size}.jpg"))
            except Exception:
                continue
            if _ok(im):
                who = f"{r.get('channel') or 'unknown channel'}{', official channel' if r.get('channel_official') else ''}"
                keep(im, 'video', f"https://i.ytimg.com/vi/{r['external_id']}/{size}.jpg", r.get('url') or '',
                     f"thumbnail of the video '{(r.get('title') or '')[:90]}' ({who}); may show other robots, people or a mock-up")
                n_vid -= 1
                break


WRONG_PHOTOS = Path(os.environ.get('GRI_WRONG_PHOTOS') or
                    '/Users/julieng/Projects/GRI/data/reports/deep-research/check-gri18-20261224/photos-to-replace.tsv')


def wrong_photo(slug: str) -> dict | None:
    """Row of the GRI#18 list of public photos that are wrong or poor (slug, photo_shows, right_picture, right_page)."""
    try:
        import csv
        with open(WRONG_PHOTOS, newline='', encoding='utf-8') as fh:
            for row in csv.DictReader(fh, delimiter='\t'):
                if row.get('slug') == slug:
                    return row
    except OSError:
        pass
    return None


def collect(entry: dict, robot: dict, out: Path, max_maker: int = 2) -> list[dict]:
    d = out / 'refs'
    d.mkdir(parents=True, exist_ok=True)
    # Capture decoded images before numbered files are deleted or reused. Only an exact
    # explicit reference (including its provenance) can reuse this model's prior image.
    explicit = {}
    for x in entry.get('ref_images') or []:
        src = (_pdf_url(x['pdf'], x.get('pdf_page', 0), x.get('pdf_image', 0), x.get('pdf_full_page') is True)
               if x.get('pdf') else x['url'])
        key = (src, x.get('page', ''), x.get('note', 'official image named by the production agent'))
        explicit[key] = bool(x.get('pdf')) and x.get('pdf_full_page') is True
    try:
        previous = json.loads((out / 'refs.json').read_text())
    except (OSError, ValueError):
        previous = []
    cached = {}
    for r in previous if isinstance(previous, list) else []:
        if not isinstance(r, dict) or r.get('kind') != 'maker':
            continue
        key = (r.get('image_url'), r.get('page'), r.get('note'))
        if not all(isinstance(v, str) for v in key) or key not in explicit:
            continue
        try:
            f = (out / r['file']).resolve()
            if f.parent != d.resolve():
                continue
            im = _image(f.read_bytes())
            if _reference_ok(im, explicit[key]):
                cached[key] = im
        except (OSError, KeyError, TypeError, ValueError):
            continue
    for f in d.glob('*'):
        f.unlink()
    refs: list[dict] = []

    def keep(im: Image.Image, kind: str, src: str, page: str, note: str) -> None:
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        f = d / f'{len(refs) + 1:02d}-{kind}.jpg'
        im.save(f, quality=88)
        refs.append({'file': f'refs/{f.name}', 'kind': kind, 'image_url': src, 'page': page, 'note': note})

    name = robot.get('name_en') or ''
    toks = tokens(name)

    def warn(page: str) -> str:
        w = other_model(page, toks)
        return f" WARNING: the source page address names '{w}', which may be a different product" if w else ''
    wrong = wrong_photo(entry.get('gri') or robot.get('slug') or '')
    if wrong:  # GRI#18 photo check: our listing photo shows another product; use the maker's own picture of this model
        pic = wrong.get('right_picture') or ''
        if pic:
            try:
                im = _image(_get(pic, 60))
                if _reference_ok(im, False):
                    keep(im, 'maker', pic, wrong.get('right_page') or '',
                         f"the maker's own picture of exactly this model (GRI#18 photo check: the GRI listing photo shows {wrong.get('photo_shows') or 'another product'} and is not used)")
            except Exception:
                pass
    if robot.get('image_url') and not wrong:
        try:
            im = _image(_get(robot['image_url'], 60))
            if im:
                src = robot.get('image_source_url') or ''
                keep(im, 'photo', robot['image_url'], src,
                     "GRI listing photo, cut out from the maker's website; may show another variant or a costume" + warn(src))
        except Exception:
            pass
    for x in entry.get('ref_images') or []:  # official images named in the catalog entry (with their page)
        src = (_pdf_url(x['pdf'], x.get('pdf_page', 0), x.get('pdf_image', 0), x.get('pdf_full_page') is True)
               if x.get('pdf') else x['url'])
        page = x.get('page', '')
        note = x.get('note', 'official image named by the production agent')
        try:
            if x.get('pdf'):
                pin = x.get('pdf_sha256')
                if 'pdf_sha256' in x and (entry.get('access') != 'maker-cad' or not page.startswith('https://')
                                          or not isinstance(pin, str) or not pin):
                    raise ValueError('pinned manual requires a private maker CAD packet and source page')
                im, src = pdf_image(x['pdf'], x.get('pdf_page', 0), x.get('pdf_image', 0),
                                    full_page=x.get('pdf_full_page') is True,
                                    **({'pinned': (out, pin)} if pin else {}),
                                    linked_from=page if x.get('linked_pdf') is True else '')
            else:
                im, src = _image(_get(x['url'], 60)), x['url']
            if _reference_ok(im, bool(x.get('pdf')) and x.get('pdf_full_page') is True):
                keep(im, 'maker', src, page, note)
                if x.get('pdf') and x.get('pdf_sha256'):
                    refs[-1]['pdf_sha256'] = x['pdf_sha256']
        except (urllib.error.URLError, TimeoutError, ConnectionError, ssl.SSLError) as exc:
            transient = (not isinstance(exc, urllib.error.HTTPError)
                         or exc.code in (408, 425, 429) or 500 <= exc.code <= 599)
            im = cached.get((src, page, note))
            if transient and im is not None and 'pdf_sha256' not in x:
                keep(im, 'maker', src, page, note)
                refs[-1]['cache_fallback'] = True
                refs[-1]['cache_fallback_reason'] = f'{type(exc).__name__}: {exc}'
        except Exception:
            pass
    seen = {r['image_url'] for r in refs}
    # A generic product index may start with a completely different model. Its
    # first unlabelled image is only a fallback when we lack a maker reference.
    have_maker = any(r['kind'] == 'maker' for r in refs)
    # Even an exact product page often contains galleries for other variants.
    # If we have attributed references, a family-only filename is not enough
    # to identify a two-part model such as PiPER X or myAGV Pro. Nor is a
    # matching suffix on an unrelated robot in the same navigation menu.
    variant = re.fullmatch(r'([a-z0-9]{2,})[\s_-]+([a-z0-9]+)', name.strip(), re.I)
    base_name = re.fullmatch(r'[a-z0-9]{3,}', name.strip(), re.I)
    got = 0
    home = ((robot.get('companies') or {}).get('website') or '').lower()
    # images that also appear on the home page are site-wide banners (e.g. a quadruped og:image on an arm page)
    banners = {u for _, u in page_images(home, [])} if home else set()
    for page in maker_pages(robot, entry.get('ref_pages')):
        if page == home and got:
            break
        for score, u in page_images(page, toks)[:8]:
            if got >= max_maker or u in seen:
                continue
            if have_maker and score <= 0:
                continue
            if have_maker and (variant or base_name):
                path = urllib.parse.unquote(urllib.parse.urlsplit(u).path)
                if variant:
                    family, suffix = variant.groups()
                    if not re.search(rf'(?<![a-z0-9]){family}[\s_-]*{suffix}(?![a-z0-9])', path, re.I):
                        continue
                elif re.search(rf'(?<![a-z0-9]){base_name.group()}[\s_-]*(?:pro|plus|mini|lite|ultra|max)(?![a-z0-9])',
                               path.rsplit('/', 1)[-1], re.I):
                    continue  # JetArm Pro is a separate product from JetArm.
            if (page == home or u in banners) and not _names_model(u, toks):
                continue  # site-wide banners need a model match in the address
            seen.add(u)
            try:
                im = _image(_get(u))
            except Exception:
                continue
            if _ok(im) and (score > 0 or (got == 0 and page != home)):
                keep(im, 'maker', u, page, "image published on the maker's page (product shot, may be a variant or an accessory)" + warn(page))
                got += 1
        if got >= max_maker:
            break
    if robot.get('id'):
        media(robot['id'], keep, seen)
    maker = (robot.get('companies') or {}).get('name_en') or ''
    for u, page in commons(f'"{maker}" {name}' if maker else name, 1):
        try:
            im = _image(_get(u))
        except Exception:
            continue
        if _ok(im):
            keep(im, 'commons', u, page, 'Wikimedia Commons search result: check that it really is this robot')
    for p in upstream_renders(entry):
        im = _image(p.read_bytes())
        if im:
            keep(im, 'upstream', p.name, entry['src'],
                 "render shipped with the source model by its authors (same engineering model, not a photo)")
    (out / 'refs.json').write_text(json.dumps(refs, indent=1))
    return refs
