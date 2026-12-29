# Shadow Robot Shadow Dexterous Hand 3D model

**Model shown:** Shadow Dexterous Hand (right)  
Specs, photos and sources: [Shadow Robot Shadow Dexterous Hand on Global Robot Index](https://globalrobotindex.com/en/robots/shadow-robot-shadow-dexterous-hand).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/shadow-robot-shadow-dexterous-hand) · [all Shadow Robot robots](https://globalrobotindex.com/en/companies/shadow-robot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`shadow_hand/right_hand.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/shadow_hand/right_hand.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (wrist, palm, fingers, thumb) for the 3D viewer; 24 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =shadow-robot-shadow-dexterous-hand`.
- Size: 0.45 m tall, 57736 triangles, 315 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/shadow-robot-shadow-dexterous-hand/`](../../review/shadow-robot-shadow-dexterous-hand/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
