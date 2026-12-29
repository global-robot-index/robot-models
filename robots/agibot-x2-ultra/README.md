# AGIBOT X2 Ultra 3D model

**Model shown:** X2 Ultra (New Version), 31 body DoF without the optional dexterous hands (nameplate "X2 Ultra -N", AgiBot model files v1.4.0)  
Interactive 3D, specs and sources: [AGIBOT X2 Ultra on Global Robot Index](https://globalrobotindex.com/en/robots/agibot-x2-ultra#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/agibot-x2-ultra) · [all AgiBot robots](https://globalrobotindex.com/en/companies/agibot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | AgiBot (agibot_x2_urdf) |
| Published as | the manufacturer's own model files |
| Repository | [AgibotTech/agibot_x2_urdf](https://github.com/AgibotTech/agibot_x2_urdf) at commit [`575cc6b988f9`](https://github.com/AgibotTech/agibot_x2_urdf/tree/575cc6b988f976c23550e0db85aa1e5475d3652d) |
| File | [`X2_URDF-v1.4.0/X2-Ultra.xml`](https://github.com/AgibotTech/agibot_x2_urdf/blob/575cc6b988f976c23550e0db85aa1e5475d3652d/X2_URDF-v1.4.0/X2-Ultra.xml) (MJCF) |
| Licence | MulanPSL-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, leg, foot, arm, head) for the 3D viewer; 31 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/agibot-x2-ultra--fb4478bc2ec1.glb) (version `fb4478bc2ec1`), or rebuild it with `python -m gri_models.build =agibot-x2-ultra`.
- Size: 1.319 m tall, 220000 triangles, 1148 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/agibot-x2-ultra/`](../../review/agibot-x2-ultra/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
