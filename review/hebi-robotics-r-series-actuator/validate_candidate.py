"""Read-only candidate checks and a local build/packet handoff record."""
import hashlib
import importlib.util
import json
from pathlib import Path

from catalog import CATALOG
from gri_models.review import evidence, state

ROOT = Path(__file__).resolve().parents[2]
KEY = 'hebi-robotics-r-series-actuator'
PACKET = ROOT / 'review' / KEY


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == '__main__':
    package = ROOT / 'robots' / KEY
    spec = importlib.util.spec_from_file_location('hebi_r8_prepare', PACKET / 'prepare.py')
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    prepare.verify(PACKET / 'sources' / 'prepared')
    entry = next(e for e in CATALOG if e['gri'] == KEY)
    manifest = json.loads((package / 'manifest.json').read_text())
    facts = json.loads((PACKET / 'facts.json').read_text())
    refs = json.loads((PACKET / 'refs.json').read_text())
    camera = json.loads((PACKET / 'camera-provenance.json').read_text())
    proof = json.loads((PACKET / 'delivery-preservation.json').read_text())
    version = state.version(KEY)
    assert version == '37d8ee140e2f'
    assert facts['model_version'] == camera['version'] == proof['version'] == version
    assert sha(package / 'model.glb') == camera['glb_sha256'] == proof['glb_sha256']
    assert camera['evidence_basis'] == evidence.evidence_basis(facts)
    assert manifest['variant'] == entry['variant']
    assert manifest['limitations'] == entry['limits']
    assert manifest['modes'] == ['orbit'] and len(manifest['bodies']) == 1 and not manifest['joints']
    assert all(body['ex'] == [0, 0, 0] for body in manifest['bodies'])
    assert manifest['license_info']['spdx'] == 'Apache-2.0'
    assert manifest['license_info']['status'] == 'allowed'
    provenance = manifest['provenance']
    assert all(provenance.get(k) for k in ['repository', 'commit', 'file', 'format', 'author', 'origin'])
    assert provenance['commit'] == '2a433147fc51381a84e9de72e9f90715daa38f34'
    assert facts['asset']['claims_to_verify'] == entry['claims']
    assert facts['model_on_gri']['limitations_shown_to_visitors'] == [x['en'] for x in entry['limits']]
    assert refs == facts['reference_images'] and len(refs) == 3
    assert {r['image_url'] for r in refs} == {r['url'] for r in entry['ref_images']}
    assert evidence.packet_renders_valid(PACKET)
    assert len(camera['captures']) == 16
    for r in camera['captures']:
        assert sha(PACKET / r['file']) == r['sha256']
    assert sha(PACKET / 'sheet.png') == camera['sheet_sha256']
    assert camera['protected_files_unchanged']
    for r in camera['maker_references']:
        assert sha(PACKET / r['file']) == r['capture_sha256']
    for c in facts['technical_checks']['build'] + facts['technical_checks']['viewer']:
        assert c['ok'], c
    assert proof['bijective_triangle_correspondence']
    assert proof['source_triangles'] == proof['delivered_triangles'] == 35912
    assert proof['missing_triangles'] == proof['extra_triangles'] == 0
    assert not list((PACKET / 'reviews').glob('*.json'))
    notice = (package / 'LICENSE').read_bytes()
    assert (PACKET / 'sources' / 'prepared' / 'LICENSE').read_bytes().strip() in notice
    assert (ROOT / 'NOTICE').read_bytes().strip() in notice
    record = dict(
        date='2026-12-07', scope='Candidate only; no independent reviews, state transition or publication',
        version=version, evidence_basis=evidence.evidence_basis(facts),
        model_sha256=sha(package / 'model.glb'), bytes=(package / 'model.glb').stat().st_size,
        wrapper_commit=provenance['commit'], supplier_commit=prepare.PIN,
        build='Original toolkit venv, GRI_WEBSITE=models-rs00-notice, exact-key --no-render; all checks passed',
        tests='47 passed: test_hebi_r8_preparation, test_combined_policy, test_packet_completeness, test_gates',
        packet='Complete existing evidence packet; three explicit maker references, standard views, '
               'eight full source-material views plus eight neutral diagnostic views of identical geometry.',
        static_modes=manifest['modes'], source_preservation=proof,
        reference_policy='Maker photo originals and restricted dimensional PDF remain local/ignored; '
                         'only URL/hash/measurement records committed.',
        review_holds=['Independent visual/evidence reviews not run. Supplier simplification of output/rear '
                      'mounting details and fasteners must be assessed; explicitly disclosed.',
                      'Public notice and normal publication prerequisites not performed in this candidate task.'],
        protected_scope='No runtime/gate/site/listing/queue changes; baseline221/2142,1307pending retained.',
        artifacts={str(p.relative_to(ROOT)): sha(p) for p in [
            package / 'manifest.json', package / 'LICENSE', package / 'README.md',
            PACKET / 'facts.json', PACKET / 'refs.json', PACKET / 'source-audit.json',
            PACKET / 'camera-provenance.json', PACKET / 'delivery-preservation.json']})
    (PACKET / 'candidate-build.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ['version', 'evidence_basis', 'model_sha256', 'bytes', 'review_holds']}, indent=2))
