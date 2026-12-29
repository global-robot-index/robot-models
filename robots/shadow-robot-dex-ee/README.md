# Shadow Robot DEX-EE 3D model

**Model shown:** DEX-EE  
Interactive 3D, specs and sources: [Shadow Robot DEX-EE on Global Robot Index](https://globalrobotindex.com/en/robots/shadow-robot-dex-ee#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/shadow-robot-dex-ee) · [all Shadow Robot robots](https://globalrobotindex.com/en/companies/shadow-robot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Shadow Robot / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`shadow_dexee/shadow_dexee.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/shadow_dexee/shadow_dexee.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (palm, fingers) for the 3D viewer; 12 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/shadow-robot-dex-ee--08e301fb5977.glb) (version `08e301fb5977`), or rebuild it with `python -m gri_models.build =shadow-robot-dex-ee`.
- Size: 0.341 m tall, 211422 triangles, 1089 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/shadow-robot-dex-ee/`](../../review/shadow-robot-dex-ee/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
