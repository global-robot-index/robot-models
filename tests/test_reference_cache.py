import io
import json
import ssl
from urllib.error import HTTPError, URLError

import numpy as np
import pytest
from PIL import Image

from gri_models.review import references as refs
from gri_models.review.references import maker_pages


URL = 'https://maker.example/rm65.png'
ENTRY = {'ref_images': [{'url': URL, 'page': 'https://maker.example/rm65',
                         'note': 'Exact official RM65 image'}]}


def image_bytes(seed):
    data = np.random.default_rng(seed).integers(0, 256, (320, 320, 3), dtype=np.uint8)
    buf = io.BytesIO()
    Image.fromarray(data).save(buf, format='PNG')
    return buf.getvalue()


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    monkeypatch.setattr(refs, 'maker_pages', lambda *a: [])
    monkeypatch.setattr(refs, 'commons', lambda *a: [])
    monkeypatch.setattr(refs, 'upstream_renders', lambda *a: [])


def fetch(monkeypatch, result):
    def get(url, *args):
        if isinstance(result, Exception):
            raise result
        return result
    monkeypatch.setattr(refs, '_get', get)


def prior(monkeypatch, tmp_path):
    fetch(monkeypatch, image_bytes(1))
    result = refs.collect(ENTRY, {}, tmp_path)
    assert len(result) == 1
    return result[0]


def test_explicit_reference_excludes_unlabelled_product_index_fallback(monkeypatch, tmp_path):
    fetch(monkeypatch, image_bytes(2))
    monkeypatch.setattr(refs, 'maker_pages', lambda *a: ['https://maker.example/catalog'])
    other, matched = 'https://maker.example/other.png', 'https://maker.example/rm65-2.png'
    monkeypatch.setattr(refs, 'page_images', lambda *a: [(0, other), (2, matched)])
    result = refs.collect(ENTRY, {'name_en': 'RM65'}, tmp_path)
    assert [r['image_url'] for r in result] == [URL, matched]


def test_family_navigation_does_not_identify_a_variant(monkeypatch):
    page = 'https://maker.example/products/piper'
    fetch(monkeypatch, b'<img src="/piper_navigation_bar.jpg?width=1200"><img src="/piper-x.jpg">')
    assert refs.page_images(page, refs.tokens('PiPER X')) == [(2, 'https://maker.example/piper-x.jpg')]


@pytest.mark.parametrize('suffix', ['X', '2'])
def test_one_hop_requires_even_single_character_variants(monkeypatch, suffix):
    page = 'https://maker.example/series'
    url = f'https://maker.example/products/piper-{suffix.lower()}-6-dof'
    fetch(monkeypatch, f'<a href="/products/piper-6-dof"></a><a href="{url}"></a>'.encode())
    assert maker_pages({'name_en': f'PiPER {suffix}', 'image_source_url': page}) == [url, page]


@pytest.mark.parametrize('model, other, related, desired', [
    ('PiPER X', 'scout_PiPER.jpg?v=piper-x', 'PiPER-XL.png', 'PiPER_X-front.jpg'),
    ('myAGV Pro', 'myCobot-Pro.jpg', '13-myagv-mobile.png', 'myAGVPro.webp'),
    ('JetArm', 'JetArm_Pro-1.png', 'jetarmPlus.jpg', 'JetArm_front.jpg'),
])
def test_exact_product_page_can_contain_another_robot_in_the_series(monkeypatch, tmp_path, model, other, related, desired):
    page = 'https://maker.example/products/' + model.lower().replace(' ', '-')
    explicit = page + '/dimension.jpg'
    exact = 'https://maker.example/gallery/' + desired
    fetch(monkeypatch, image_bytes(2))
    monkeypatch.setattr(refs, 'maker_pages', lambda *a: [page])
    monkeypatch.setattr(refs, 'page_images', lambda *a: [
        (3, 'https://maker.example/' + other),
        (2, 'https://maker.example/' + related), (2, exact)])
    entry = {'ref_images': [{'url': explicit, 'page': page}]}
    result = refs.collect(entry, {'name_en': model}, tmp_path)
    assert [r['image_url'] for r in result] == [explicit, exact]


def test_reach_digits_in_media_ids_are_not_model_references(monkeypatch):
    page = 'https://maker.example/products'
    fetch(monkeypatch, b'<img src="/20261231/1798700363_607708.JPG">'
                       b'<img src="/20251124/1763947090_386008.jpg">'
                       b'<img src="/arm/R700.jpg"><img alt="TRH002-700-150-S" src="/42.jpg">')
    result = refs.page_images(page, refs.tokens('TRH002-700-150-S'))
    assert [url.rsplit('/', 1)[-1] for score, url in result if score] == ['R700.jpg', '42.jpg']


@pytest.mark.parametrize('error', [
    URLError('temporary failure'), ssl.SSLError('TLS interrupted'), TimeoutError(),
    HTTPError(URL, 503, 'unavailable', {}, None),
])
def test_failure_after_valid_download_reuses_exact_provenance(monkeypatch, tmp_path, error):
    original = prior(monkeypatch, tmp_path)
    fetch(monkeypatch, error)
    for _ in range(2):
        result = refs.collect(ENTRY, {}, tmp_path)
        assert len(result) == 1
        for key in ('image_url', 'page', 'note'):
            assert result[0][key] == original[key]
        assert result[0]['cache_fallback'] is True
        assert type(error).__name__ in result[0]['cache_fallback_reason']
        assert refs._ok(refs._image((tmp_path / result[0]['file']).read_bytes()))
        assert json.loads((tmp_path / 'refs.json').read_text()) == result


def test_changed_url_same_filename_not_reused(monkeypatch, tmp_path):
    prior(monkeypatch, tmp_path)
    fetch(monkeypatch, URLError('temporary'))
    changed = {'ref_images': [dict(ENTRY['ref_images'][0], url='https://other.example/rm65.png')]}
    assert refs.collect(changed, {}, tmp_path) == []


@pytest.mark.parametrize('data', [b'', b'corrupt'])
def test_corrupt_cache_rejected(monkeypatch, tmp_path, data):
    original = prior(monkeypatch, tmp_path)
    (tmp_path / original['file']).write_bytes(data)
    fetch(monkeypatch, URLError('temporary'))
    assert refs.collect(ENTRY, {}, tmp_path) == []


def test_fresh_download_wins(monkeypatch, tmp_path):
    original = prior(monkeypatch, tmp_path)
    old = (tmp_path / original['file']).read_bytes()
    fresh = image_bytes(2)
    fetch(monkeypatch, fresh)
    result = refs.collect(ENTRY, {}, tmp_path)
    assert 'cache_fallback' not in result[0]
    actual = (tmp_path / result[0]['file']).read_bytes()
    expected = io.BytesIO()
    refs._image(fresh).save(expected, format='JPEG', quality=88)
    assert actual == expected.getvalue()
    assert actual != old


@pytest.mark.parametrize('error', [
    URLError('temporary'),
    HTTPError(URL, 404, 'missing', {}, None),
])
def test_cache_miss_stays_missing(monkeypatch, tmp_path, error):
    fetch(monkeypatch, error)
    assert refs.collect(ENTRY, {}, tmp_path) == []


def test_permanent_http_failure_does_not_reuse(monkeypatch, tmp_path):
    prior(monkeypatch, tmp_path)
    fetch(monkeypatch, HTTPError(URL, 404, 'missing', {}, None))
    assert refs.collect(ENTRY, {}, tmp_path) == []
