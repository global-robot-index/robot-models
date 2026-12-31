# UFACTORY BIO Gripper 3D model

**Model shown:** BIO Gripper G2  
Interactive 3D, specs and sources: [UFACTORY BIO Gripper on Global Robot Index](https://globalrobotindex.com/en/robots/ufactory-bio-gripper#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ufactory-bio-gripper) · [all UFACTORY robots](https://globalrobotindex.com/en/companies/ufactory) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | UFACTORY (xarm_ros2) |
| Published as | the manufacturer's own model files |
| Repository | [xArm-Developer/xarm_ros2](https://github.com/xArm-Developer/xarm_ros2) at commit [`ac736c92b02d`](https://github.com/xArm-Developer/xarm_ros2/tree/ac736c92b02de7ca7e0be6f737d77d46707464d8) |
| File | [`xarm_description/urdf/xarm_device.urdf.xacro`](https://github.com/xArm-Developer/xarm_ros2/blob/ac736c92b02de7ca7e0be6f737d77d46707464d8/xarm_description/urdf/xarm_device.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (gripper, fingers) for the 3D viewer; 0 documented joints kept.
- Standalone tool: bio_gripper_base_link and all descendants; removed fixed mount bio_gripper_fix and host robot.
- Colours: one main colour per part as shown in the maker's photo for bio_gripper_left_finger, bio_gripper_right_finger
- Motion: 2 joints are excluded from animation by the package motion filter, which animates only the joints it matches (left_finger_joint, right_finger_joint)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static tool only. The host arm, external cables and hoses are not shown. The pose does not indicate working stroke. The supplied model omits the metal strip on top of the housing and the round side port. Finger finishes are simplified.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/ufactory-bio-gripper--0de1f2343450.glb) (version `0de1f2343450`), or rebuild it with `python -m gri_models.build =ufactory-bio-gripper`.
- Size: 0.064 m tall, 14214 triangles, 74 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ufactory-bio-gripper/`](../../review/ufactory-bio-gripper/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
