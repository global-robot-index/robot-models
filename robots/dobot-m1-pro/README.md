# Dobot M1 Pro 3D model

**Model shown:** M1 Pro (Dobot model file m1pro_description)  
Interactive 3D, specs and sources: [Dobot M1 Pro on Global Robot Index](https://globalrobotindex.com/en/robots/dobot-m1-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dobot-m1-pro) · [all Dobot robots](https://globalrobotindex.com/en/companies/dobot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Dobot (M1Pro-ROS) |
| Published as | the manufacturer's own model files |
| Repository | [Dobot-Arm/M1Pro-ROS](https://github.com/Dobot-Arm/M1Pro-ROS) at commit [`561c9ceb55d7`](https://github.com/Dobot-Arm/M1Pro-ROS/tree/561c9ceb55d7d94de9df6d684a05172330155354) |
| File | [`m1pro_description/urdf/m1pro_description.urdf`](https://github.com/Dobot-Arm/M1Pro-ROS/blob/561c9ceb55d7d94de9df6d684a05172330155354/m1pro_description/urdf/m1pro_description.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, flange) for the 3D viewer; 4 documented joints kept.
- Joint ranges from the maker's published specifications: joint2 -1.4835 to 1.4835, joint3 -2.2689 to 2.2689, joint4 -6.2832 to 6.2832
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dobot-m1-pro--b1462fa6fd17.glb) (version `b1462fa6fd17`), or rebuild it with `python -m gri_models.build =dobot-m1-pro`.
- Size: 0.688 m tall, 48598 triangles, 246 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dobot-m1-pro/`](../../review/dobot-m1-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
