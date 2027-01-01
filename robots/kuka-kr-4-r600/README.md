# KUKA KR 4 R600 3D model

**Model shown:** KR 4 R600  
Interactive 3D, specs and sources: [KUKA KR 4 R600 on Global Robot Index](https://globalrobotindex.com/en/robots/kuka-kr-4-r600#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kuka-kr-4-r600) · [all KUKA robots](https://globalrobotindex.com/en/companies/kuka) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | KUKA (kuka_robot_descriptions) |
| Published as | the manufacturer's own model files |
| Repository | [kuka-ros/kuka_robot_descriptions](https://github.com/kuka-ros/kuka_robot_descriptions) at commit [`5ddbc41ce872`](https://github.com/kuka-ros/kuka_robot_descriptions/tree/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d) |
| File | [`kuka_agilus_support/urdf/kr4_r600.urdf.xacro`](https://github.com/kuka-ros/kuka_robot_descriptions/blob/5ddbc41ce8726fd680bcc19562d78bcabfbdf96d/kuka_agilus_support/urdf/kr4_r600.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Pose: initial joint positions from the ros2_control block of the source files joint_2=-1.5708, joint_3=1.5708
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Colours: one main colour per part as shown in the maker's photo for base_link, link_6
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The base and tool flange use flat grey finishes. Small fasteners, connector details and markings are simplified. The side opening and connectors under the wrist cover visible in some photos are not shown in this model.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kuka-kr-4-r600--c5a1287b57fb.glb) (version `c5a1287b57fb`), or rebuild it with `python -m gri_models.build =kuka-kr-4-r600`.
- Size: 0.698 m tall, 46921 triangles, 256 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kuka-kr-4-r600/`](../../review/kuka-kr-4-r600/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
