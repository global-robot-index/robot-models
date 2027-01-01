# AgileX Robotics PiPER X 3D model

**Model shown:** PiPER X with spherical wrist and AgileX parallel gripper  
Interactive 3D, specs and sources: [AgileX Robotics PiPER X on Global Robot Index](https://globalrobotindex.com/en/robots/agilex-robotics-piper-x#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/agilex-robotics-piper-x) · [all AgileX Robotics robots](https://globalrobotindex.com/en/companies/agilex-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | AgileX Robotics (MIT copyright: aalicecc) |
| Published as | the manufacturer's own model files |
| Repository | [agilexrobotics/agx_arm_urdf](https://github.com/agilexrobotics/agx_arm_urdf) at commit [`680fa925cd00`](https://github.com/agilexrobotics/agx_arm_urdf/tree/680fa925cd00db7e2628563d2edc5540963045de) |
| File | [`piper_x/urdf/piper_x_with_gripper_description.xacro`](https://github.com/agilexrobotics/agx_arm_urdf/blob/680fa925cd00db7e2628563d2edc5540963045de/piper_x/urdf/piper_x_with_gripper_description.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 5 component groups (base, shoulder, arm, wrist, gripper) for the 3D viewer; 0 documented joints kept.
- ROS data repository mounted at agx_arm_description/agx_arm_urdf
- Colours: darkest neutral finishes lifted to display grey 0.27 for contrast
- Motion: 9 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint1, joint2, joint3, joint4, joint5, joint6, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Six-axis PiPER X with a spherical wrist and the optional AgileX parallel gripper. The 669 mm nominal reach excludes the gripper. This fixed pose does not show travel limits or load capacity. Markings, surface colours, finger pads, ports, lights and fasteners are simplified. External cables are omitted.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/agilex-robotics-piper-x--3dc0dfd04211.glb) (version `3dc0dfd04211`), or rebuild it with `python -m gri_models.build =agilex-robotics-piper-x`.
- Size: 0.566 m tall, 220000 triangles, 1155 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/agilex-robotics-piper-x/`](../../review/agilex-robotics-piper-x/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
