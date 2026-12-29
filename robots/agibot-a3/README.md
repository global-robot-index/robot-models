# AGIBOT A3 3D model

**Model shown:** A3, body version P1.0 (AgiBot model file a3_p1d0, the latest of four versions)  
Interactive 3D, specs and sources: [AGIBOT A3 on Global Robot Index](https://globalrobotindex.com/en/robots/agibot-a3#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/agibot-a3) · [all AgiBot robots](https://globalrobotindex.com/en/companies/agibot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | AgiBot (A3-A3U-robot-model) |
| Published as | the manufacturer's own model files |
| Repository | [AgibotTech/A3-A3U-robot-model](https://github.com/AgibotTech/A3-A3U-robot-model) at commit [`4a7d69bd5d09`](https://github.com/AgibotTech/A3-A3U-robot-model/tree/4a7d69bd5d09a1d4f92e3954dcd60bfbb98d2a77) |
| File | [`a3_p1d0/urdf/model.urdf`](https://github.com/AgibotTech/A3-A3U-robot-model/blob/4a7d69bd5d09a1d4f92e3954dcd60bfbb98d2a77/a3_p1d0/urdf/model.urdf) (URDF) |
| Licence | MulanPSL-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, head, arm, hand, leg, foot) for the 3D viewer; 31 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** AgiBot publishes model files for four A3 body versions (T2.0, T2.5, T3.0 and P1.0); this model uses the latest, P1.0, which may differ in details from the robot you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/agibot-a3--2116a8159212.glb) (version `2116a8159212`), or rebuild it with `python -m gri_models.build =agibot-a3`.
- Size: 1.722 m tall, 220000 triangles, 1075 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/agibot-a3/`](../../review/agibot-a3/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
