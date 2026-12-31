# UFACTORY Gripper Lite 3D model

**Model shown:** Gripper Lite  
Interactive 3D, specs and sources: [UFACTORY Gripper Lite on Global Robot Index](https://globalrobotindex.com/en/robots/ufactory-gripper-lite#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ufactory-gripper-lite) · [all UFACTORY robots](https://globalrobotindex.com/en/companies/ufactory) · [all 3D models](https://globalrobotindex.com/en/3d-models).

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
- Standalone tool: uflite_gripper_link and all descendants; removed fixed mount gripper_fix and host robot.
- Colours: one main colour per part as shown in the maker's photo for uflite_finger1, uflite_finger2
- Motion: 2 joints are excluded from animation by the package motion filter, which animates only the joints it matches (finger_joint1, finger_joint2)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static tool only. The host arm, external cables and hoses are not shown. The pose does not indicate working stroke. Finger colour is approximate.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/ufactory-gripper-lite--0ffca379d817.glb) (version `0ffca379d817`), or rebuild it with `python -m gri_models.build =ufactory-gripper-lite`.
- Size: 0.081 m tall, 11048 triangles, 59 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ufactory-gripper-lite/`](../../review/ufactory-gripper-lite/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
