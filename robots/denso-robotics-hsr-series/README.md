# Denso Robotics HSR Series 3D model

**Model shown:** HSR065A1-N32, 650 mm reach (DENSO model files "hsr065a1_n32")  
Interactive 3D, specs and sources: [Denso Robotics HSR Series on Global Robot Index](https://globalrobotindex.com/en/robots/denso-robotics-hsr-series#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/denso-robotics-hsr-series) · [all Denso Robotics robots](https://globalrobotindex.com/en/companies/denso-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | DENSO WAVE (denso_robot_ros2) |
| Published as | the manufacturer's own model files |
| Repository | [DENSORobot/denso_robot_ros2](https://github.com/DENSORobot/denso_robot_ros2) at commit [`2805694999b0`](https://github.com/DENSORobot/denso_robot_ros2/tree/2805694999b0375861e632426b5abc484d9a9936) |
| File | [`denso_robot_descriptions/urdf/denso_robot.urdf.xacro`](https://github.com/DENSORobot/denso_robot_ros2/blob/2805694999b0375861e632426b5abc484d9a9936/denso_robot_descriptions/urdf/denso_robot.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, flange) for the 3D viewer; 3 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** DENSO builds the HSR in 480, 550 and 650 mm reach versions; this model shows the 650 mm HSR065A1-N32.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/denso-robotics-hsr-series--73736e8873eb.glb) (version `73736e8873eb`), or rebuild it with `python -m gri_models.build =denso-robotics-hsr-series`.
- Size: 0.554 m tall, 9542 triangles, 57 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/denso-robotics-hsr-series/`](../../review/denso-robotics-hsr-series/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
