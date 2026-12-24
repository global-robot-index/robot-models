"""Sizes in dimension texts, the three-side size check, and the rule that a changed page text stops a view."""
import pytest

from gri_models import maker_cad
from gri_models.sources.figures import boxes, named


@pytest.mark.parametrize('text,want', [
    ('124 × 29 × 27 mm (W × H × D)', [[124, 29, 27]]),
    ('144.54 × 34.61 × 35.79 mm (W × H × D) (with mounting base 144.54 × 45.35 × 38.64 mm)', [[144.54, 34.61, 35.79]]),
    ('920 × 480 × 585 mm standing (L × W × H) (folded 930 × 630 × 200 mm)', [[920, 480, 585], [930, 630, 200]]),
    ('Φ 62.5 × H 73 mm', [[62.5, 62.5, 73]]),
    ('71 × 80.2 mm (Ø × L)', [[71, 71, 80.2]]),
    ('400 × 121,6 × 188 mm', [[400, 121.6, 188]]),
    ('9.05 × 10.4 × 2.36 inch', [[229.87, 264.16, 59.944]]),
    ('116 × 41 × 15 cm', [[1160, 410, 150]]),
    ('162 mm × 120 mm × 103 mm (base) (base only)', []),
    ('chassis 600 × 600 mm (L × W), height 1730 mm max', []),
    ('QFN40 5 × 5', []),
])
def test_boxes(text, want):
    assert [b['mm'] for b in boxes(text)] == want


def test_named():
    assert named('height 601 mm, dual-arm span 1,596 mm') == {'height': 601}
    assert named('hand length 160 mm, maximum palm width 78.5 mm') == {'length': 160}
    assert named('120 mm (H)') == {'height': 120}
    assert named('Ø 149 mm') == {'diameter': 149}


def model(*mm):
    return {'slug': 'x', 'size_m': [v / 1000 for v in mm], 'joints': []}


def check(m, text, **kw):
    spec = {'measure': 'box', 'spec': 'dimensions_mm', 'text': text, 'boxes': boxes(text)}
    return maker_cad.size_check(m, spec, live_text=lambda s, f: kw.get('now', text))


def test_box_any_orientation_and_small_parts():
    assert check(model(27.6, 124.2, 29), '124 × 29 × 27 mm')[0]          # 0.6 mm on 27 mm: within 1 mm
    assert not check(model(12.4, 2.9, 2.7), '124 × 29 × 27 mm')[0]       # wrong unit
    assert not check(model(90, 25, 30), '124 × 29 × 27 mm')[0]           # the smaller sister model


def test_box_two_sides_need_the_longest_and_the_third_stays_close():
    ok, why = check(model(124, 29, 30.5), '124 × 29 × 27 mm')
    assert ok and '2 of 3 sides' in why and '30.5 against 27 mm (13 %)' in why
    assert not check(model(124, 29, 40), '124 × 29 × 27 mm')[0]          # same width, other length of the series
    assert not check(model(140, 29, 27), '124 × 29 × 27 mm')[0]          # longest side differs


def test_box_folded_or_unfolded():
    ok, why = check(model(390, 105, 390), '105 × 146 × 146 mm folded, 105 × 390 × 390 mm unfolded')
    assert ok and 'unfolded' in why


def test_changed_text_on_the_page_stops_the_view():
    ok, why = check(model(124, 29, 27), '124 × 29 × 27 mm', now='130 × 29 × 27 mm')
    assert not ok and 'differs from the live' in why


def test_adjustable_height():
    spec = {'measure': 'height', 'spec': 'height_cm', 'figure_mm': 1350, 'figure_max_mm': 1770}
    m = model(400, 300, 1500)
    assert maker_cad.size_check(m, spec, live=lambda s, f: 135)[0]
    assert not maker_cad.size_check(model(400, 300, 1000), spec, live=lambda s, f: 135)[0]
