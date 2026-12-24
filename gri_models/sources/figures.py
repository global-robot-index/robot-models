"""The figures GRI publishes for a listing, for size checks and review packets.

Confirmed figures (view claim_review_approved, the one the website reads: two separate readings of the maker's
page agreed) come first; the older table robot_specs only fills fields that have no confirmed figure.
Until 24 Dec 2026 the 3D checks read robot_specs alone and saw no size for 115 listings that show one.

    figures([robot id, ...])  -> {robot id: {field: {'num', 'max', 'unit', 'text', 'url', 'confirmed'}}}
    boxes(text)               -> [{'mm': [a, b, c], 'note': ...}] from "124 × 29 × 27 mm (W × H × D)"
    named(text)               -> {'height': mm, 'length': mm, 'diameter': mm} from "height 683 mm"
"""
from __future__ import annotations

import re

NUM = r'\d+(?:[.,]\d+)*'
UNIT = r'(?:(?:mm|cm|m|inches|inch|in|ft)(?![a-z²³])|"(?=\W|$))'
TO_MM = {'mm': 1.0, 'cm': 10.0, 'm': 1000.0, 'inches': 25.4, 'inch': 25.4, 'in': 25.4, '"': 25.4, 'ft': 304.8}
_BOX = re.compile(rf'(?P<d>[ØøΦφ⌀]\s*)?(?P<a>{NUM})\s*(?P<ua>{UNIT})?\s*[×xX*]\s*(?P<d2>[ØøΦφ⌀]\s*)?(?:[HLWD]\s*)?(?P<b>{NUM})\s*(?P<ub>{UNIT})?'
                  rf'(?:\s*[×xX*]\s*(?P<c>{NUM})\s*(?P<uc>{UNIT})?)?')
# numbers about something else than the whole product
_NOT_WHOLE = re.compile(r'base only|\(base\)|chassis|packag|carton|shipping|cut-?out|tray|cabin|platform|load|controller|control box|'
                        r'mounting (plate|base|surface)|footprint|screen|display|bin|compartment|leader arm', re.I)


def number(s: str) -> float:
    """'121,6' is 121.6 (decimal comma), '1,596' is 1596 (thousands)."""
    if ',' in s and '.' not in s:
        head, _, tail = s.rpartition(',')
        return float(s.replace(',', '')) if len(tail) == 3 and head.replace(',', '').isdigit() and head != '0' else float(s.replace(',', '.'))
    return float(s.replace(',', ''))


def boxes(text: str | None) -> list[dict]:
    """Every size of the whole product in a dimension text, in mm, with the words around it (up to the next size)."""
    text = (text or '').replace('（', '(').replace('）', ')')
    hits = list(_BOX.finditer(text))
    out = []
    for i, h in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(text)
        after = text[h.end():end]
        before = text[(hits[i - 1].end() if i else 0):h.start()]
        words_before = re.split(r'[,;)(]', before)[-1].strip(' :')
        # words after this size belong to it until the comma, semicolon or open bracket that introduces the next one
        words_after = after
        if i + 1 < len(hits):
            words_after = after[:after.rfind('(')] if after.rfind('(') > after.rfind(')') else re.split(r'[,;]', after)[0]
        note = ' '.join(f'{words_before} {words_after}'.split()).strip(' ,;.')
        units = [h.group(u) for u in ('ua', 'ub', 'uc') if h.group(u)]
        if not units:
            continue
        k = TO_MM[units[-1]]
        vals = [number(h.group(g)) * k for g in ('a', 'b', 'c') if h.group(g)]
        if len(vals) == 2 and (h.group('d') or h.group('d2') or re.search(r'[ØøΦφ⌀]|\bdia', after[:24])):
            round_first = bool(h.group('d')) or not h.group('d2')
            if re.search(r'\(\s*[LH]\s*×\s*[ØΦ⌀]', after[:24]):
                round_first = False
            vals = [vals[0], vals[0], vals[1]] if round_first else [vals[0], vals[1], vals[1]]
        if _NOT_WHOLE.search(note) or min(vals) <= 0:
            continue
        out.append({'mm': [round(v, 3) for v in vals], 'note': note[:120]})
    return out


def named(text: str | None) -> dict:
    """Single sizes with their name: 'height 683 mm', 'hand length 160 mm', 'Ø 53 mm'."""
    out = {}
    text = text or ''
    for key, rx in (('height', rf'(?:^|[,;(]\s*)(?:standing |overall |total )?height\s*(?:of\s*)?(?:about |approx\.? |≈\s*)?({NUM})\s*({UNIT})'),
                    ('length', rf'(?:^|[,;(]\s*)(?:hand |overall |total )?length\s*(?:of\s*)?(?:about |approx\.? |≈\s*)?({NUM})\s*({UNIT})'),
                    ('diameter', rf'(?:^|[,;(]\s*)(?:body |outer |outside )?(?:diameter\s*|[ØøΦφ⌀]\s*)({NUM})\s*({UNIT})')):
        m = re.search(rx, text, re.I)
        if m:
            out[key] = round(number(m.group(1)) * TO_MM[m.group(2).lower()], 3)
    m = re.match(rf'({NUM})\s*({UNIT})\s*(?:\(H\)|height)', text, re.I)
    if m and 'height' not in out:
        out['height'] = round(number(m.group(1)) * TO_MM[m.group(2).lower()], 3)
    return out


def figures(robot_ids) -> dict[str, dict[str, dict]]:
    """Published figures by robot id and field; a confirmed one replaces the older table's."""
    from . import gri_db
    ids, out = sorted(set(robot_ids)), {}
    for i in range(0, len(ids), 40):
        part = ','.join(ids[i:i + 40])
        for r in gri_db.rest_all('robot_specs?select=robot_id,field_key,value_num,value_max,value_text,unit&is_current=eq.true'
                                 f'&robot_id=in.({part})&order=id'):
            if r.get('value_num') is None and not r.get('value_text'):
                continue
            out.setdefault(r['robot_id'], {}).setdefault(r['field_key'], {
                'num': r.get('value_num'), 'max': r.get('value_max'), 'unit': r.get('unit'), 'text': r.get('value_text'),
                'url': None, 'confirmed': False})
        seen = set()
        for r in gri_db.rest_all('claim_review_approved?select=claim_id,robot_id,field_key,payload,presentation,source_url'
                                 f'&robot_id=in.({part})&order=claim_id'):
            k = (r['robot_id'], r['field_key'])
            if k in seen:
                continue
            seen.add(k)
            p = r['payload'] or {}
            out.setdefault(r['robot_id'], {})[r['field_key']] = {
                'num': p.get('value_num'), 'max': p.get('value_max'), 'unit': p.get('unit'),
                'text': (r['presentation'] or {}).get('en') or p.get('value_text'), 'url': r.get('source_url'), 'confirmed': True}
    return out


def as_specs(robot_id: str) -> list[dict]:
    """The rows a review packet shows: field, value and unit, with the maker's page for confirmed figures."""
    rows = []
    for field, v in sorted(figures([robot_id]).get(robot_id, {}).items()):
        row = {'field_key': field, 'value_num': v['num'], 'value_max': v['max'], 'unit': v['unit'],
               'value_text': v['text'] if v['confirmed'] or v['num'] is None else None,
               'confirmed_twice_on': v['url'] if v['confirmed'] else None}
        rows.append({k: x for k, x in row.items() if x not in (None, '')})
    return rows
