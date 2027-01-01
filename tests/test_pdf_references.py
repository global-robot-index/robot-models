import hashlib
import io
import json
from urllib.error import URLError

import numpy as np
import pytest
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

from gri_models.review import references as refs


URL = 'https://maker.example/manual.pdf'


def vector_pdf(width=600, height=800):
    writer = PdfWriter()
    page = writer.add_blank_page(width, height)
    stream = DecodedStreamObject()
    # A monochrome vector diagram plus separate legend marks near the page bottom.
    stream.set_data(b'0 G 3 w 100 300 400 400 re S 100 80 200 20 re S')
    page[NameObject('/Contents')] = writer._add_object(stream)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def embedded_pdf():
    pixels = np.random.default_rng(42).integers(0, 256, (320, 320, 3), dtype=np.uint8)
    out = io.BytesIO()
    Image.fromarray(pixels).save(out, format='PDF')
    return out.getvalue()


def entry(full_page, page=0):
    return {'ref_images': [{'pdf': URL, 'pdf_page': page, 'pdf_full_page': full_page,
                            'page': URL, 'note': 'Official diagram and legend'}]}


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    monkeypatch.setattr(refs, 'maker_pages', lambda *a: [])
    monkeypatch.setattr(refs, 'commons', lambda *a: [])
    monkeypatch.setattr(refs, 'upstream_renders', lambda *a: [])


def fetch(monkeypatch, data):
    def get(*args, **kwargs):
        if isinstance(data, Exception):
            raise data
        return data
    monkeypatch.setattr(refs, '_get', get)


def test_fractional_point_drawing_fits_the_raster_limit(monkeypatch):
    fetch(monkeypatch, vector_pdf(width=1207.56, height=824.882))
    im, _ = refs.pdf_image(URL, full_page=True)
    assert im.size == (refs.MAX_SIDE, 684)


def test_private_download_renders_only_pinned_pdf_not_stale_image(monkeypatch, tmp_path):
    monkeypatch.setattr(refs, '_get', lambda *a, **kw: pytest.fail('unexpected network request'))
    data = vector_pdf()
    digest = hashlib.sha256(data).hexdigest()
    src = tmp_path / 'sources' / f'{digest}.pdf'
    src.parent.mkdir()
    src.write_bytes(data)
    model = entry(True)
    model['ref_images'][0]['pdf_sha256'] = digest
    assert not refs.collect(model, {}, tmp_path)
    model['access'] = 'maker-cad'
    ref, = refs.collect(model, {}, tmp_path)
    assert ref['pdf_sha256'] == digest and ref['image_url'] == URL + '#page=1'
    (tmp_path / 'refs.json').write_text(json.dumps([ref]))
    src.write_bytes(vector_pdf(400))
    assert not refs.collect(model, {}, tmp_path)
    src.unlink()
    assert not refs.collect(model, {}, tmp_path)


def test_vector_only_page_preserves_diagram_legend_and_provenance(monkeypatch, tmp_path):
    data = vector_pdf()
    assert len(PdfReader(io.BytesIO(data)).pages[0].images) == 0
    fetch(monkeypatch, data)
    im, url = refs.pdf_image(URL, full_page=True)
    assert url == URL + '#page=1'
    assert im.mode == 'RGB'
    assert im.size == (750, 1000)
    pixels = np.asarray(im)
    assert pixels[120:640].min() == 0  # upper diagram
    assert pixels[870:910].min() == 0  # bottom legend, not cropped
    result = refs.collect(entry(True), {}, tmp_path)
    assert len(result) == 1  # monochrome vector pages must bypass the photo filter
    assert result[0]['image_url'] == url
    assert result[0]['page'] == URL
    assert result[0]['note'] == 'Official diagram and legend'
    with Image.open(tmp_path / result[0]['file']) as saved:
        assert saved.size == im.size


def test_embedded_default_still_extracts_original_image(monkeypatch, tmp_path):
    data = embedded_pdf()
    fetch(monkeypatch, data)
    expected = PdfReader(io.BytesIO(data)).pages[0].images[0].image.convert('RGB')
    actual, url = refs.pdf_image(URL)
    assert url == URL + '#page=1&image=1'
    assert actual.size == (320, 320)
    assert np.array_equal(np.asarray(actual), np.asarray(expected))
    config = entry(False)
    del config['ref_images'][0]['pdf_full_page']
    assert refs.collect(config, {}, tmp_path)[0]['image_url'] == url


@pytest.mark.parametrize('old_mode', [False, True])
def test_cache_cannot_cross_pdf_modes(monkeypatch, tmp_path, old_mode):
    fetch(monkeypatch, embedded_pdf())
    assert len(refs.collect(entry(old_mode), {}, tmp_path)) == 1
    fetch(monkeypatch, URLError('temporary'))
    assert refs.collect(entry(not old_mode), {}, tmp_path) == []


def test_full_page_cache_retains_monochrome_page(monkeypatch, tmp_path):
    fetch(monkeypatch, vector_pdf())
    original = refs.collect(entry(True), {}, tmp_path)[0]
    fetch(monkeypatch, URLError('temporary'))
    result = refs.collect(entry(True), {}, tmp_path)
    assert result[0]['cache_fallback'] is True
    assert result[0]['image_url'] == original['image_url']


@pytest.mark.parametrize('page', [-1, 1, 2001])
@pytest.mark.parametrize('full_page', [False, True])
def test_invalid_page_fails_closed(monkeypatch, tmp_path, page, full_page):
    fetch(monkeypatch, vector_pdf())
    with pytest.raises(ValueError):
        refs.pdf_image(URL, page, full_page=full_page)
    assert refs.collect(entry(full_page, page), {}, tmp_path) == []


def test_invalid_pdf_does_not_reuse_cached_page(monkeypatch, tmp_path):
    fetch(monkeypatch, vector_pdf())
    assert refs.collect(entry(True), {}, tmp_path)
    fetch(monkeypatch, b'not a PDF')
    assert refs.collect(entry(True), {}, tmp_path) == []


def test_pdf_limits(monkeypatch):
    fetch(monkeypatch, vector_pdf(width=refs.MAX_PDF_PAGE_POINTS + 1))
    with pytest.raises(ValueError, match='dimensions'):
        refs.pdf_image(URL, full_page=True)
    fetch(monkeypatch, vector_pdf())
    monkeypatch.setattr(refs, 'MAX_PDF_BYTES', 10)
    with pytest.raises(ValueError, match='download limit'):
        refs.pdf_image(URL, full_page=True)


def test_download_limit_bounds_read_and_closes_response(monkeypatch):
    class Response(io.BytesIO):
        def read(self, size=-1):
            assert size == 11
            return super().read(size)
    response = Response(b'x' * 20)
    monkeypatch.setattr(refs._OPENER, 'open', lambda *a, **kw: response)
    with pytest.raises(ValueError, match='download limit'):
        refs._get(URL, max_bytes=10)
    assert response.closed


def test_linked_drawing_uses_only_the_verified_product_origin(monkeypatch, tmp_path):
    page = 'https://maker.example/servo?lang=en'
    image = 'https://cdn.example/servo.pdf'
    requests = []

    def respond(request, timeout):
        requests.append((request.full_url, request.get_header('Referer')))
        if request.full_url == page:
            return io.BytesIO(f'<div data-text2="{image}"></div>'.encode())
        return io.BytesIO(vector_pdf())

    monkeypatch.setattr(refs._OPENER, 'open', respond)
    config = entry(True)
    config['ref_images'][0].update(page=page, pdf=image, linked_pdf=True)
    record, = refs.collect(config, {}, tmp_path)
    assert requests == [(page, None), (image, 'https://maker.example/')]
    assert record['page'] == page and record['image_url'] == image + '#page=1'
    with pytest.raises(ValueError, match='not linked'):
        refs.pdf_image(image[:-1], full_page=True, linked_from=page)
    assert requests[2:] == [(page, None)]
