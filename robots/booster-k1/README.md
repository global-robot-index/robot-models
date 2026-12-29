# Booster Robotics K1 3D model

**Model shown:** K1 (22 DoF)  
Interactive 3D, specs and sources: [Booster Robotics K1 on Global Robot Index](https://globalrobotindex.com/en/robots/booster-k1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/booster-k1) · [all Booster Robotics robots](https://globalrobotindex.com/en/companies/booster-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Booster Robotics (booster_assets) |
| Published as | the manufacturer's own model files |
| Repository | [BoosterRobotics/booster_assets](https://github.com/BoosterRobotics/booster_assets) at commit [`12a97516f574`](https://github.com/BoosterRobotics/booster_assets/tree/12a97516f57469078707afb587a5f84c1cb110d1) |
| File | [`robots/K1/K1_22dof.xml`](https://github.com/BoosterRobotics/booster_assets/blob/12a97516f57469078707afb587a5f84c1cb110d1/robots/K1/K1_22dof.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, head, arm, leg, foot) for the 3D viewer; 22 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/booster-k1--926f4e9d083b.glb) (version `926f4e9d083b`), or rebuild it with `python -m gri_models.build =booster-k1`.
- Size: 0.955 m tall, 220000 triangles, 1107 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/booster-k1/`](../../review/booster-k1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
