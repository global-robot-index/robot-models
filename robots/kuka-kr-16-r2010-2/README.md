# KUKA KR 16 R2010-2 3D model

**Model shown:** KR 16 R2010-2  
Interactive 3D, specs and sources: [KUKA KR 16 R2010-2 on Global Robot Index](https://globalrobotindex.com/en/robots/kuka-kr-16-r2010-2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kuka-kr-16-r2010-2) · [all KUKA robots](https://globalrobotindex.com/en/companies/kuka) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | KUKA (kuka_robot_descriptions) |
| Published as | the manufacturer's own model files |
| Repository | [kuka-ros/kuka_robot_descriptions](https://github.com/kuka-ros/kuka_robot_descriptions) at commit [`5ddbc41ce872`](https://github.com/kuka-ros/kuka_robot_descriptions/tree/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d) |
| File | [`kuka_cybertech_support/urdf/kr16_r2010_2.urdf.xacro`](https://github.com/kuka-ros/kuka_robot_descriptions/blob/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d/kuka_cybertech_support/urdf/kr16_r2010_2.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Pose: initial joint positions from the ros2_control block of the source files joint_2=-1.5708, joint_3=1.5708
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kuka-kr-16-r2010-2--af14d8d3aa31.glb) (version `af14d8d3aa31`), or rebuild it with `python -m gri_models.build =kuka-kr-16-r2010-2`.
- Size: 1.722 m tall, 220000 triangles, 1055 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kuka-kr-16-r2010-2/`](../../review/kuka-kr-16-r2010-2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
