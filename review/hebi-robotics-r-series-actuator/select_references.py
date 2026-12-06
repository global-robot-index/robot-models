"""Keep only the three explicitly documented HEBI R8 comparison references."""
import json
from pathlib import Path

from catalog import CATALOG

KEY = 'hebi-robotics-r-series-actuator'
PACKET = Path(__file__).resolve().parent

if __name__ == '__main__':
    entry = next(e for e in CATALOG if e['gri'] == KEY)
    allowed = {r['url'] for r in entry['ref_images']}
    refs = json.loads((PACKET / 'refs.json').read_text())
    kept = [r for r in refs if r['image_url'] in allowed]
    excluded = [r for r in refs if r['image_url'] not in allowed]
    if {r['image_url'] for r in kept} != allowed:
        raise ValueError('Missing explicit R8 references')
    facts = json.loads((PACKET / 'facts.json').read_text())
    if list((PACKET / 'reviews').glob('*.json')):
        raise ValueError('Do not change a packet with existing independent reviews')
    facts['reference_images'] = kept
    (PACKET / 'refs.json').write_text(json.dumps(kept, indent=1) + '\n')
    (PACKET / 'facts.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False) + '\n')
    if excluded:
        record = dict(
            scope='Candidate-only reference selection; no image editing, runtime policy change or review verdict',
            reason='Automatic maker-page collection also returned T-Series and X-Series images. '
                   'They are not R8 comparison evidence. Preserve three explicitly sourced references.',
            included=kept, excluded=excluded)
        (PACKET / 'reference-selection.json').write_text(json.dumps(record, indent=2) + '\n')
    print(f'{len(kept)} explicit references retained; {len(excluded)} unrelated automatic references excluded')
