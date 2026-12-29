# Fanuc CRX-5iA 3D model

**Model shown:** CRX-5iA  
Interactive 3D, specs and sources: [Fanuc CRX-5iA on Global Robot Index](https://globalrobotindex.com/en/robots/fanuc-crx-5ia#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fanuc-crx-5ia) · [all Fanuc robots](https://globalrobotindex.com/en/companies/fanuc) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`fanuc_crx5ia/crx5ia.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/fanuc_crx5ia/crx5ia.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/fanuc-crx-5ia--b69c2e98a430.glb) (version `b69c2e98a430`), or rebuild it with `python -m gri_models.build =fanuc-crx-5ia`.
- Size: 0.656 m tall, 91448 triangles, 447 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fanuc-crx-5ia/`](../../review/fanuc-crx-5ia/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
