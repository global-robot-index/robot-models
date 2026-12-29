# KUKA KR CYBERTECH 3D model

**Model shown:** KR 35 R1840-3 (one type of the KR CYBERTECH family)  
Interactive 3D, specs and sources: [KUKA KR CYBERTECH on Global Robot Index](https://globalrobotindex.com/en/robots/kuka-kr-cybertech#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kuka-kr-cybertech) · [all KUKA robots](https://globalrobotindex.com/en/companies/kuka) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | KUKA (kuka_robot_descriptions) |
| Published as | the manufacturer's own model files |
| Repository | [kuka-ros/kuka_robot_descriptions](https://github.com/kuka-ros/kuka_robot_descriptions) at commit [`5ddbc41ce872`](https://github.com/kuka-ros/kuka_robot_descriptions/tree/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d) |
| File | [`kuka_cybertech_support/urdf/kr35_r1840_3.urdf.xacro`](https://github.com/kuka-ros/kuka_robot_descriptions/blob/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d/kuka_cybertech_support/urdf/kr35_r1840_3.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Pose: initial joint positions from the ros2_control block of the source files joint_2=-1.5708, joint_3=1.5708
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** KUKA builds the KR CYBERTECH in several payload and reach types; this model shows the KR 35 R1840-3, so its size can differ from the figures listed for the family.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kuka-kr-cybertech--95c850d9b968.glb) (version `95c850d9b968`), or rebuild it with `python -m gri_models.build =kuka-kr-cybertech`.
- Size: 1.548 m tall, 216067 triangles, 1104 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kuka-kr-cybertech/`](../../review/kuka-kr-cybertech/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
