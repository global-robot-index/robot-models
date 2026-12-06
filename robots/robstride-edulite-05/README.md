# RobStride EduLite 05 — auto-checked preparation candidate

**Not published or independently reviewed.** Existing listing:
`robstride-edulite-05`, actuator. Production work dated 7 December 2026.

## Source chain

- Prepared URDF/STL: Global Robot Index, commit
  `fe3abd67dae27850a0cef7e8a52e09bbea55ef3c`,
  `review/robstride-edulite-05/sources/prepared/el05.urdf`.
  This is the actual nonempty source file in top-level package provenance.
- Supplier: [RobStride/EDULITE_A3](https://github.com/RobStride/EDULITE_A3/tree/088b166cf08ec110c1d6c3af42f0a73468b847cb),
  commit `088b166cf08ec110c1d6c3af42f0a73468b847cb`,
  `hardware/step/Edulite_A3.step`, SHA256
  `1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972`.
- Original source-defined product `EL05_L5`; all 647 faces / six shells / one
  valid solid retained. Original geometry placement and units recorded in
  [`preparation.json`](preparation.json), copied byte-for-byte from the pinned source.
- Preparation code and URDF: GRI Apache-2.0. Geometry: RobStride MIT,
  Copyright (c) 2026 RobStride. [`LICENSE`](LICENSE) includes both complete licences
  and GRI NOTICE. The reference CAD from Product_Information is not an input.

This is a supplier-simplified static exterior, not the combined 106-mm arm STL.
Hardware revision is unmarked. Detailed internals and fasteners may differ from
the reference 18-solid maker CAD. 93.2% source-vertex alignment is **not exact
surface equivalence**. Uniform grey, no labels, textures, inferred physical
properties or motion. Orbit only, no exploded view or internal presentation.

## Preparation versus standard web build

The isolated OCP preparation preserves 205,508 triangles, including four zero-area
triangles. The original toolkit's standard exporter welds vertices and fixes
winding/normals; gltfpack then optimises/compresses at requested ratio 1.000.
Raw GLB still has 205,508 triangles and four zero-area triangles. Compressed GLB
index accessor declares **205,504 triangles**. This reduction is disclosed, not
silently attributed to the supplier or claimed as exact surface preservation.
The package manifest's face count is the toolkit's input estimate.

Prepared envelope: 46.000000 × 45.994498 × 47.000006 mm.
Display rotation/centering/grounding gives x/y/z dimensions
46.000000 × 47.000006 × 45.994498 mm; no scale change.

## Holds and handoff

- Version `1508caa23c80` passes all eight standard technical checks. The original
  SPDX ordering failed exact-string policy matching; semantically equivalent
  `MIT AND Apache-2.0` is already allowed. Full notices remain unchanged.
  No policy or gate exception was made.
- No viewer test, visual review, evidence review or publication has been run.
- Parent workflow must review the exact final version and retained source evidence.
- Original STEP, full maker manual, untouched extracted page 9 and comparison CAD
  are saved locally under `review/robstride-edulite-05/sources/original/`.
  Pinned URLs and hashes are in `review/robstride-edulite-05/preparation-evidence.json`.
- Build observations/version: `review/robstride-edulite-05/build-report.json`.
  Reproduction instructions: [`docs/el05-preparation.md`](../../docs/el05-preparation.md).
