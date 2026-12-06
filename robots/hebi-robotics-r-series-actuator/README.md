# HEBI R-Series — R8 straight-connector candidate

**Candidate only; not reviewed or published.** Model version `37d8ee140e2f`.

Existing listing: [HEBI R-Series Actuator](https://globalrobotindex.com/en/robots/hebi-robotics-r-series-actuator).
This model shows the **R8 straight-connector exterior, gear ratio unspecified**,
not every R-Series size or connector configuration.

## Pinned source chain

- Maker: [HEBI Robotics/hebi_description](https://github.com/HebiRobotics/hebi_description/tree/1e2d56fd2531be7c68c17e41a0a3ffae6d95a145),
  `meshes/R8.stl`, SHA256
  `64afb7a1f6c51b80a62dfd8614dd9df1279ed8fb9e6530bc8737a0204c47b8ea`.
- GRI static wrapper:
  [r8.urdf at 2a433147fc51381a84e9de72e9f90715daa38f34](https://github.com/global-robot-index/robot-models/blob/2a433147fc51381a84e9de72e9f90715daa38f34/review/hebi-robotics-r-series-actuator/sources/prepared/r8.urdf).
  Adjacent `preparation.json` records source bytes, units, material and closure.
- Full source and GRI preparation Apache-2.0 terms plus GRI NOTICE are in [LICENSE](LICENSE).

## Preparation and delivery

The complete maker mesh is retained byte-for-byte: 35,912 triangles and all 29
connected shells. GRI adds one static URDF link with documented scale `0.001`
and source black RGBA `0.1 0.1 0.1 1`. There is no shell cutting, internal
animation, shaft split or exploded view.

Maker straight-connector envelope: **156 × 78 × 51 mm**. The source and delivered
model match these dimensions. `model.glb` is a local ignored build artifact,
188,660 bytes; SHA256
`23843526cf726c29b8ea31f0eaff66c21089997601fc4d6dbfcd7cdcbbb0e999`.
Only orbit is enabled.

`delivery-preservation.json` verifies a one-to-one correspondence for all 35,912
source and delivered triangles after documented unit/display transforms: zero
missing or extra triangles; maximum corner difference `4.122e-9 m`. This is a
production-side preservation check, not independent product-completeness approval.

Output/rear mounting-hole details and fasteners are simplified or omitted.
Uniform black does not reproduce the physical translucent cover, labels or
varied finishes. Threads and connector details are simplified. No ratio,
torque, internals, manufacturing-fit or full-surface-equivalence claim.

## Review packet

[`review/hebi-robotics-r-series-actuator/`](../../review/hebi-robotics-r-series-actuator/)
contains source records, facts, reference metadata, preparation and camera recipes.
Local `renders/` includes both original-material and explicitly labelled neutral
diagnostic views of the entire delivered geometry: output face, rear mounting
face, connector end, opposite end, oblique faces and both sides.

Maker product/wiring photos and coordinate schematic are local comparison
references, not public package assets. The restricted dimensional PDF stays in
ignored local `sources/`; public records include only its URL, hash and measured
dimensions. No redistribution permission is inferred for references.

Build command (original toolkit environment):

```sh
PYTHONPATH=.:/Users/julieng/Projects/GRI/data/pipeline \
GRI_WEBSITE=/Users/julieng/Projects/GRI/worktrees/models-rs00-notice \
/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python \
  -m gri_models.build =hebi-robotics-r-series-actuator --no-render
```

After normal `evidence.build(entry)` packet generation, run candidate
`select_references.py` then `render_views.py` with the same environment.
Independent visual/evidence reviews and normal publication prerequisites remain.
