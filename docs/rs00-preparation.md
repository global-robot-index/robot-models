# RobStride 00 — intact supplier STEP preparation

7 December 2026. Candidate for existing listing `robstride-00`, 14 N.m integrated
QDD actuator. Baseline 220 / 2,142; no independent review or publication approval.

## Source, grant and exact selection

- RobStride/EDULITE_A3 at `088b166cf08ec110c1d6c3af42f0a73468b847cb`,
  `hardware/step/Edulite_A3.step`; 28,837,491 bytes, SHA256
  `1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972`.
- Full root MIT, Copyright (c) 2026 RobStride, SHA256
  `28b230c6ce4c5b518321781b9e673b71badea6552f5e90c588126d28bf897994`.
  Pinned untruncated tree has no nested licence/notice. Maker README explicitly
  includes STEP hardware materials and RS00 motors at L1–L3.
- Exactly one XCAF free shape `RS00-L1`, valid one solid/six shells/297 faces,
  fingerprint `15f7b2d521ff8a7f513b7ac51484eb5dab6a35b2f4cf68bf3ff0180237360ba6`.
  Fingerprint hashes sorted rounded vertices, face areas/centroids, counts and volume.
  It is version/placement-specific, not a universal surface equivalence algorithm.
- Original bounds approximately `[-27.857142857,-28.5,-51]..[29.142857143,28.5,1]` mm.
  No arbitrary cuts, healing, welding, removal, recentering or neighbour substitution.

## Reproduction

Use isolated CPython 3.12.16 and `ops/rs00-requirements.txt`; never add OCP to the
toolkit runtime. This candidate script adapts the tested EL05 preparation method
without changing that script, importers, renderer defaults, gates or policy.

```sh
"$OCP_PY" ops/prepare_rs00.py --step "$INPUT/a3-CAD.step" \
  --license "$INPUT/edulite-LICENSE" --output "$NEW_EMPTY_OUTPUT"
RS00_INPUT="$INPUT" RS00_PYTHON="$OCP_PY" \
  /Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python \
  -m pytest -q tests/test_rs00_preparation.py
```

Tests include two independent-process preparations and byte comparison, bad source
hash, ambiguous/missing/neighbour selection, actual changed fingerprint, units,
original placement, malformed mesh and rehashed external-URDF/scale tampering.

STEP metres → explicitly configured OCP millimetres → metre STL once (0.001).
Apply original face locations once, identity URDF. Retain all 297 faces/six shells,
179,278 triangles, including **32 zero-area triangles**. Serial tessellation:
0.02 mm absolute deflection, 0.1 rad angular tolerance. Canonical cyclic ordering
preserves winding; sorted triangles make stable STL bytes. STL SHA256:
`7b5d1fdbc2bbb8e2709d4017f5ed139df9ee912f67817c5a1e69c69fb14bdd38`.

Outputs are `rs00.urdf`, adjacent `rs00.stl`, exact supplier `LICENSE`, and
`preparation.json` containing supplier pin/hash, selector, placement, units,
converter file/hash/versions and output hashes. GRI code/URDF is Apache-2.0.
Use allowed expression `MIT AND Apache-2.0`, including GRI LICENSE and NOTICE.
Commit prepared closure before referencing it via a real Git-pinned catalog URI.

## Identity evidence and limitations

Maker reference pin: RobStride/Product_Information at
`9dcbce6df00bfe5a887fd6839ec1f64b2a230778`, `Product Literature/CAN2.0/RS00/`.
Keep full `RS00User Manual260713.pdf`, full drawing PDF page 8/printed 7,
labelled cover and standalone maker photographs in the review packet from the start.
Reference CAD `RS00-20261117.stp` and photos are comparison evidence only: do not
transfer A3 MIT to them or incorporate their geometry into the preparation.

Rigid comparison only: x'=x-0.642857142857141, y'=-y, z'=-z-5 mm.
Ø57 body, Ø35 output pilot and Ø50/Ø38/Ø27 mounting patterns agree, as do the three
locating holes/triangular output pockets. Main front/output planes coincide;
rear cover is at 46.0 versus 46.1 mm. Body lengths 51 and 51.1 mm both fit the
manual's 51±1 mm plus 1-mm projection. This does not prove why CAD designers differ.
Sampled source→reference surfaces: 91.22% within 0.25 mm; reverse only 63.16%.
This is **not exact surface equivalence**.

Source connector regions are shallow unpopulated recesses, not detailed sockets
and contacts. Fasteners, threads, hole depths, seams and internals are simplified.
Revision and electronics/protocol variant are unmarked. Uniform grey; no inferred
colour, label, texture, physics or manufacturing-fit claim. Static orbit-only
exterior, no animation, exploded view or internals. Missing arm URDF meshes do not
affect this intact standalone component's dependency closure.

## Build and handoff

Build with the original toolkit venv:
`python -m gri_models.build '=robstride-00' --no-render`.
Standard exporter welding/winding fixes and gltfpack compression are downstream
display processing, not intact source preparation. Record actual raw/compressed
triangle counts and bounds; do not equate manifest input estimates to output counts.
Use candidate-only camera recipe for output/rear/both connectors through existing
packet APIs. Viewer/technical checks are not independent visual/evidence review.
No site changes or publication are part of this candidate task.
