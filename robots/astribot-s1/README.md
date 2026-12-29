# Astribot S1 3D model

**Model shown:** Astribot S1 (Astribot model file s1.xml, release v2.1.2)  
Interactive 3D, specs and sources: [Astribot S1 on Global Robot Index](https://globalrobotindex.com/en/robots/astribot-s1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/astribot-s1) · [all Astribot robots](https://globalrobotindex.com/en/companies/astribot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Astribot (astribot_descriptions) |
| Published as | the manufacturer's own model files |
| Repository | [Astribot-Dev/astribot_descriptions](https://github.com/Astribot-Dev/astribot_descriptions) at commit [`273fbfba177d`](https://github.com/Astribot-Dev/astribot_descriptions/tree/273fbfba177dbc68b2ce197de9b0854223ee733c) |
| File | [`astribot_s1/model/mjcf/robot/s1.xml`](https://github.com/Astribot-Dev/astribot_descriptions/blob/273fbfba177dbc68b2ce197de9b0854223ee733c/astribot_s1/model/mjcf/robot/s1.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, torso, head, arm, hand) for the 3D viewer; 36 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/astribot-s1--e07aac304b90.glb) (version `e07aac304b90`), or rebuild it with `python -m gri_models.build =astribot-s1`.
- Size: 1.706 m tall, 220000 triangles, 1151 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/astribot-s1/`](../../review/astribot-s1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
