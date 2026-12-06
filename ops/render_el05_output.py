"""Candidate-only underside views of the delivered EL05 GLB, using existing packet APIs.

Run from the toolkit root with the original venv and GRI_WEBSITE set. No model,
renderer defaults, facts, references or review records are changed.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np

from gri_models.review import evidence, state

ROOT = Path(__file__).resolve().parents[1]
KEY = 'robstride-edulite-05'
MODEL_SHA = 'c36d869efa3e3ff13dd7954b8175c641ad1af0b7364adfd54e28e7421a3141c5'
VERSION = '1508caa23c80'
VIEWS = [('closeup-output-bottom', 0, -90), ('closeup-output-oblique', -50, -60)]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    package, packet = ROOT / 'robots' / KEY, ROOT / 'review' / KEY
    model = package / 'model.glb'
    if sha(model.read_bytes()) != MODEL_SHA or state.version(KEY) != VERSION:
        raise ValueError('Unexpected model/version; reassess camera recipe for changed geometry')
    manifest = json.loads((package / 'manifest.json').read_bytes())
    facts = json.loads((packet / 'facts.json').read_bytes())
    refs = json.loads((packet / 'refs.json').read_bytes())
    protected = [model, package / 'manifest.json', packet / 'facts.json', packet / 'refs.json']
    protected += [p for p in (packet / 'reviews').glob('*.json')]
    before = {p: sha(p.read_bytes()) for p in protected}
    temporary = Path('/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode')
    # Decode the actual compressed GLB with the same model-check.ts used by packets.
    # A separate scratch dump leaves the parent's existing viewer-check/view/dump untouched.
    with tempfile.TemporaryDirectory(prefix='el05-output-decode-', dir=temporary) as tmp:
        dump = Path(tmp)
        check = evidence.viewer_check(model, manifest, dump)
        if any(not c.get('ok') for c in check.get('checks', []) if c.get('level') == 'block'):
            raise ValueError('Delivered GLB viewer check failed')
        if not (dump / 'dump.bin').is_file():
            raise ValueError('No decoded delivered geometry')
        vertices, colours, pieces = evidence.load_dump(dump)
        dump_hashes = {p.name: sha(p.read_bytes()) for p in dump.glob('dump.*')}
    geometry_hash = sha(vertices.tobytes())
    captures = []
    for name, yaw, pitch in VIEWS:
        path = packet / 'renders' / f'{name}.png'
        # Full geometry, original per-vertex colours, no clipping/frame crop or explode offset.
        evidence._save(path, vertices, colours, yaw, pitch,
                       f'EL05 delivered GLB - {name.removeprefix("closeup-")} (camera only)')
        captures.append({
            'file': str(path.relative_to(packet)), 'sha256': sha(path.read_bytes()),
            'camera': {'projection': 'orthographic', 'yaw_degrees': yaw, 'pitch_degrees': pitch,
                       'world_direction_toward_camera': evidence._project(np.eye(3), yaw, pitch)[:, 2].tolist(),
                       'world_to_view_row_vector_matrix': evidence._project(np.eye(3), yaw, pitch).tolist(),
                       'framing': 'all projected model vertices, standard 6% padding; no crop'},
            'size_px': [800, 800],
        })
    if sha(vertices.tobytes()) != geometry_hash:
        raise ValueError('Rendering mutated decoded positions')
    # Same discovery/order used by evidence.refresh_refs: closeup-*.png is supported.
    # Add the views to the sheet without refreshing unchanged maker references or facts.
    order = [name for name, _, _ in evidence.VIEWS] + ['exploded-front', 'exploded-perspective', 'parts']
    rd = packet / 'renders'
    files = [(name, rd / f'{name}.png') for name in order if (rd / f'{name}.png').exists()]
    files += [(p.stem, p) for p in sorted(rd.glob('closeup-*.png'))]
    old_sheet_hash = sha((packet / 'sheet.png').read_bytes())
    backup = temporary / f'el05-sheet-before-output-{old_sheet_hash}.png'
    if not backup.exists():
        backup.write_bytes((packet / 'sheet.png').read_bytes())
    evidence.sheet(packet, files, refs, 'RobStride EduLite 05 - delivered model and maker references')
    if not evidence.packet_renders_valid(packet):
        raise ValueError('Packet render validation failed')
    for path, digest in before.items():
        if sha(path.read_bytes()) != digest:
            raise ValueError(f'Protected file changed: {path}')
    provenance = {
        'purpose': 'Production-side additional camera evidence; no completeness verdict',
        'model_version': VERSION, 'model_sha256': MODEL_SHA,
        'evidence_basis': evidence.evidence_basis(facts),
        'recipe': {'file': 'ops/render_el05_output.py', 'sha256': sha(Path(__file__).read_bytes()),
                   'command': 'GRI_WEBSITE=/Users/julieng/Projects/GRI/worktrees/models-robinw-notice-reconcile '
                              '/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python '
                              '-m ops.render_el05_output'},
        'implementation_sha256': {
            str(p.relative_to(ROOT)): sha(p.read_bytes())
            for p in [ROOT / 'gri_models/review/evidence.py', ROOT / 'gri_models/review/raster.py']
        },
        'decoder': {'file': str(evidence.SITE / 'scripts/model-check.ts'),
                    'sha256': sha((evidence.SITE / 'scripts/model-check.ts').read_bytes()),
                    'dump_hashes': dump_hashes},
        'geometry': {'decoded_vertices': len(vertices), 'pieces': len(pieces),
                     'decoded_positions_sha256': geometry_hash,
                     'bounds_m': [vertices.min(axis=0).tolist(), vertices.max(axis=0).tolist()],
                     'policy': 'Whole unmodified delivered GLB; no model rotation, rescale, selection, repair, '
                               'clipping, explosion or geometry edits. Camera projection only. '
                               'Existing rasterizer ignores zero-area triangles and uses z-buffer occlusion.'},
        'captures': captures, 'sheet_sha256': sha((packet / 'sheet.png').read_bytes()),
        'maker_references': [{**ref, 'capture_sha256': sha((packet / ref['file']).read_bytes())} for ref in refs],
        'reviews_unchanged': {str(p.relative_to(packet)): digest for p, digest in before.items()
                              if p.parent == packet / 'reviews'},
        'integration': 'renders/closeup-*.png files are included by the existing refresh_refs sheet mechanism. '
                       'This candidate script builds that same sheet list without network reference changes. '
                       'After a full packets --force regeneration, rerun this recipe to restore the additional sheet views.',
    }
    (packet / 'output-face-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print(json.dumps({'version': VERSION, 'evidence_basis': provenance['evidence_basis'],
                      'captures': captures, 'protected_files_unchanged': True}, indent=2))


if __name__ == '__main__':
    main()
