"""Whole delivered-GLB inspection cameras using existing packet renderer APIs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
from gri_models.review import evidence, state

ROOT = Path(__file__).resolve().parents[2]
KEY = 'hebi-robotics-r-series-actuator'
VERSION = '37d8ee140e2f'
MODEL_SHA = '23843526cf726c29b8ea31f0eaff66c21089997601fc4d6dbfcd7cdcbbb0e999'
VIEWS = [
    ('closeup-output-face', 0, 90),
    ('closeup-rear-mounting-face', 0, -90),
    ('closeup-connector-end', 90, 0),
    ('closeup-opposite-end', -90, 0),
    ('closeup-output-connectors-oblique', 55, 40),
    ('closeup-rear-connectors-oblique', 55, -40),
    ('closeup-side-plus', 0, 0),
    ('closeup-side-minus', 180, 0),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    package, packet = ROOT / 'robots' / KEY, ROOT / 'review' / KEY
    model = package / 'model.glb'
    if state.version(KEY) != VERSION or sha(model.read_bytes()) != MODEL_SHA:
        raise ValueError('Unexpected candidate version/GLB; reassess cameras')
    manifest = json.loads((package / 'manifest.json').read_bytes())
    facts = json.loads((packet / 'facts.json').read_bytes())
    refs = json.loads((packet / 'refs.json').read_bytes())
    protected = [model, package / 'manifest.json', packet / 'facts.json', packet / 'refs.json']
    protected += list((packet / 'reviews').glob('*.json'))
    before = {path: sha(path.read_bytes()) for path in protected}
    scratch = Path('/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode')
    with tempfile.TemporaryDirectory(prefix='hebi-r8-camera-', dir=scratch) as tmp:
        dump = Path(tmp)
        check = evidence.viewer_check(model, manifest, dump)
        if any(not c.get('ok') for c in check.get('checks', []) if c.get('level') == 'block'):
            raise ValueError('Delivered GLB viewer check failed')
        vertices, colours, pieces = evidence.load_dump(dump)
        dump_hashes = {p.name: sha(p.read_bytes()) for p in dump.glob('dump.*')}
    geometry_hash = sha(vertices.tobytes())
    colour_hash = sha(colours.tobytes())
    captures = []
    for name, yaw, pitch in VIEWS:
        path = packet / 'renders' / f'{name}.png'
        evidence._save(path, vertices, colours, yaw, pitch,
                       f'HEBI R8 delivered GLB — {name.removeprefix("closeup-")}')
        captures.append(dict(file=str(path.relative_to(packet)), sha256=sha(path.read_bytes()),
                             yaw_degrees=yaw, pitch_degrees=pitch,
                             direction_toward_camera=evidence._project(np.eye(3), yaw, pitch)[:, 2].tolist(),
                             framing='Whole geometry; standard padding; no crop, clipping, selection or explode'))
        # Supplement the dark original material with explicitly labelled diagnostic shading.
        # The model and source-colour captures above remain unchanged.
        diagnostic = packet / 'renders' / f'{name}-neutral.png'
        evidence._save(diagnostic, vertices, np.full_like(colours, 190), yaw, pitch,
                       f'R8 neutral diagnostic — {name.removeprefix("closeup-")}')
        captures.append(dict(file=str(diagnostic.relative_to(packet)),
                             sha256=sha(diagnostic.read_bytes()), yaw_degrees=yaw, pitch_degrees=pitch,
                             shading='Diagnostic RGB190,190,190, NOT source material; identical whole geometry',
                             framing='Whole geometry; same camera/padding; no crop or clipping'))
    if sha(vertices.tobytes()) != geometry_hash:
        raise ValueError('Camera rendering changed geometry')
    if sha(colours.tobytes()) != colour_hash:
        raise ValueError('Diagnostic shading changed source colours')
    files = [(name + ' (neutral)', packet / 'renders' / f'{name}-neutral.png') for name, _, _ in VIEWS]
    files += [(name, packet / 'renders' / f'{name}.png') for name in ['perspective', 'parts']]
    evidence.sheet(packet, files, refs, 'HEBI R-Series — R8 straight connector, gear ratio unspecified')
    if not evidence.packet_renders_valid(packet):
        raise ValueError('Incomplete packet renders')
    for path, digest in before.items():
        if sha(path.read_bytes()) != digest:
            raise ValueError(f'Protected file changed: {path}')
    record = dict(
        purpose='Production-side inspection cameras, not an independent review verdict',
        version=VERSION, glb_sha256=MODEL_SHA, evidence_basis=evidence.evidence_basis(facts),
        recipe_file=str(Path(__file__).relative_to(ROOT)), recipe_sha256=sha(Path(__file__).read_bytes()),
        geometry=dict(decoded_vertices=len(vertices), pieces=len(pieces),
                      decoded_positions_sha256=geometry_hash,
                      bounds_m=[vertices.min(0).tolist(), vertices.max(0).tolist()],
                      source_colours_sha256=colour_hash,
                      policy='Entire unchanged delivered GLB. Eight source-colour views plus eight explicitly '
                             'labelled neutral diagnostic views; no geometric modifications.'),
        decoded_payload_hashes=dump_hashes, viewer_check=check,
        captures=captures, sheet_sha256=sha((packet / 'sheet.png').read_bytes()),
        maker_references=[{**r, 'capture_sha256': sha((packet / r['file']).read_bytes())} for r in refs],
        protected_files_unchanged=True,
        redistribution='Renders, reference images and composite sheet stay local; public record contains hashes/URLs.')
    (packet / 'camera-provenance.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'version': VERSION, 'captures': len(captures), 'geometry': record['geometry']}, indent=2))


if __name__ == '__main__':
    main()
