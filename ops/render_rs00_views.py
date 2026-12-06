"""Candidate-only whole-GLB output/rear/connector cameras through existing packet APIs."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
from gri_models.review import evidence, state

ROOT = Path(__file__).resolve().parents[1]
KEY = 'robstride-00'
MODEL_SHA = '1c87014b413b6f1a3877ebd46f9605459441f0bd9d142d2428de308c98de8fb0'
VERSION = '3f669a69a79d'
VIEWS = [('closeup-output', 0, 90), ('closeup-rear-mount', 0, -90),
         ('closeup-connector-plus-x', -90, 0), ('closeup-connector-minus-x', 90, 0),
         ('closeup-output-oblique', -50, 60), ('closeup-rear-oblique', 50, -60),
         ('closeup-connector-plus-oblique', -65, -15),
         ('closeup-connector-minus-oblique', 115, -15)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    package, packet = ROOT / 'robots' / KEY, ROOT / 'review' / KEY
    model = package / 'model.glb'
    if sha(model.read_bytes()) != MODEL_SHA or state.version(KEY) != VERSION:
        raise ValueError('Unexpected model/version; reassess camera recipe')
    manifest = json.loads((package / 'manifest.json').read_bytes())
    facts = json.loads((packet / 'facts.json').read_bytes())
    refs = json.loads((packet / 'refs.json').read_bytes())
    protected = [model, package / 'manifest.json', packet / 'facts.json', packet / 'refs.json']
    protected += list((packet / 'reviews').glob('*.json'))
    before = {p: sha(p.read_bytes()) for p in protected}
    scratch = Path('/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode')
    with tempfile.TemporaryDirectory(prefix='rs00-camera-decode-', dir=scratch) as tmp:
        dump = Path(tmp)
        check = evidence.viewer_check(model, manifest, dump)
        if any(not c.get('ok') for c in check.get('checks', []) if c.get('level') == 'block'):
            raise ValueError('Delivered GLB viewer check failed')
        vertices, colours, pieces = evidence.load_dump(dump)
        dump_hashes = {p.name: sha(p.read_bytes()) for p in dump.glob('dump.*')}
    geometry_hash = sha(vertices.tobytes())
    captures = []
    for name, yaw, pitch in VIEWS:
        path = packet / 'renders' / f'{name}.png'
        evidence._save(path, vertices, colours, yaw, pitch,
                       f'RS00 delivered GLB - {name.removeprefix("closeup-")} (camera only)')
        captures.append(dict(file=str(path.relative_to(packet)), sha256=sha(path.read_bytes()),
                             yaw_degrees=yaw, pitch_degrees=pitch,
                             direction_toward_camera=evidence._project(np.eye(3), yaw, pitch)[:, 2].tolist(),
                             framing='Whole geometry, standard padding; no crop/clipping/selection/explode'))
    if sha(vertices.tobytes()) != geometry_hash:
        raise ValueError('Camera rendering mutated geometry')
    # Existing sheet displays ten model views and two refs: prioritize this candidate's
    # inspection faces, full drawing and standalone photo; all other files remain available.
    order = [name for name, _, _ in VIEWS] + ['perspective', 'parts']
    rd = packet / 'renders'
    files = [(name, rd / f'{name}.png') for name in order if (rd / f'{name}.png').exists()]
    old = (packet / 'sheet.png').read_bytes()
    backup = scratch / f'rs00-sheet-before-cameras-{sha(old)}.png'
    if not backup.exists():
        backup.write_bytes(old)
    drawing = [r for r in refs if r['image_url'].endswith('#page=8')]
    photos = [r for r in refs if '.png' in r['image_url']]
    if len(drawing) != 1 or not photos:
        raise ValueError('Full drawing and standalone maker photo required')
    evidence.sheet(packet, files, drawing + photos, 'RobStride 00 - delivered model and maker references')
    if not evidence.packet_renders_valid(packet):
        raise ValueError('Packet render validation failed')
    for p, digest in before.items():
        if sha(p.read_bytes()) != digest:
            raise ValueError(f'Protected file changed: {p}')
    record = dict(
        purpose='Production-side camera evidence only; no independent completeness verdict',
        version=VERSION, model_sha256=MODEL_SHA, evidence_basis=evidence.evidence_basis(facts),
        recipe=dict(file='ops/render_rs00_views.py', sha256=sha(Path(__file__).read_bytes()),
                    command='PYTHONPATH=.:/Users/julieng/Projects/GRI/data/pipeline '
                            'GRI_WEBSITE=/Users/julieng/Projects/GRI/worktrees/models-el05-notice '
                            '/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python -m ops.render_rs00_views'),
        geometry=dict(decoded_vertices=len(vertices), pieces=len(pieces),
                      decoded_positions_sha256=geometry_hash,
                      bounds_m=[vertices.min(0).tolist(), vertices.max(0).tolist()],
                      policy='Unchanged delivered GLB and vertex colours; camera only'),
        decoder=dict(file=str(evidence.SITE / 'scripts/model-check.ts'),
                     sha256=sha((evidence.SITE / 'scripts/model-check.ts').read_bytes()), dump_hashes=dump_hashes),
        implementation_sha256={str(p.relative_to(ROOT)): sha(p.read_bytes())
                               for p in [ROOT / 'gri_models/review/evidence.py', ROOT / 'gri_models/review/raster.py']},
        captures=captures, sheet_sha256=sha((packet / 'sheet.png').read_bytes()),
        maker_references=[{**r, 'capture_sha256': sha((packet / r['file']).read_bytes())} for r in refs],
        integration='Existing closeup-*.png files, candidate ordering prioritizes eight inspection views plus '
                    'perspective/parts and drawing/photo within standard sheet limits. Cover and standard views '
                    'remain available separately. Rerun after full packet regeneration.',
        protected_files_unchanged=True)
    (packet / 'camera-provenance.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
