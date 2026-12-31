# UFACTORY G2 Gripper 3D model

**Model shown:** Gripper G2  
Interactive 3D, specs and sources: [UFACTORY G2 Gripper on Global Robot Index](https://globalrobotindex.com/en/robots/ufactory-g2-gripper#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ufactory-g2-gripper) · [all UFACTORY robots](https://globalrobotindex.com/en/companies/ufactory) · [all 3D models](https://globalrobotindex.com/en/3d-models).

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
- Standalone tool: xarm_gripper_base_link and all descendants; removed fixed mount gripper_fix and host robot.
- Removed isolated export speck on xarm_gripper_base_link: 300 faces near [-0.249856, 0.473153, 0.099976] m.
- Colours: one main colour per part as shown in the maker's photo for left_outer_knuckle, left_finger, left_inner_knuckle, right_outer_knuckle, right_finger, right_inner_knuckle
- Motion: 6 joints are excluded from animation by the package motion filter, which animates only the joints it matches (drive_joint, left_finger_joint, left_inner_knuckle_joint, right_outer_knuckle_joint, right_finger_joint, right_inner_knuckle_joint)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static tool only. The host arm, external cables and hoses are not shown. The pose does not indicate working stroke. Fingers and linkages use grey finishes for clarity. The lighter pad faces are not separately coloured.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/ufactory-g2-gripper--6f35a2488f68.glb) (version `6f35a2488f68`), or rebuild it with `python -m gri_models.build =ufactory-g2-gripper`.
- Size: 0.167 m tall, 75355 triangles, 372 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ufactory-g2-gripper/`](../../review/ufactory-g2-gripper/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
