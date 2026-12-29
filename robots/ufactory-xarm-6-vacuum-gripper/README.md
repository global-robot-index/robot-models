# UFACTORY xArm 6 3D model, configurator version

**Model shown:** xArm 6 with the Vacuum Gripper (UFACTORY model files, xacro argument add_vacuum_gripper)  
An add-on version shown in the official configurator on [UFACTORY xArm 6 on Global Robot Index](https://globalrobotindex.com/en/robots/ufactory-xarm-6#configure) for: vacuum-gripper.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ufactory-xarm-6) · [all UFACTORY robots](https://globalrobotindex.com/en/companies/ufactory) · [all 3D models](https://globalrobotindex.com/en/3d-models).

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
- Links grouped into 5 component groups (base, arm, wrist, flange, gripper) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** UFACTORY's model does not include the control box that runs the arm (AC, or DC as an option).

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/ufactory-xarm-6-vacuum-gripper--10e81b052d86.glb) (version `10e81b052d86`), or rebuild it with `python -m gri_models.build =ufactory-xarm-6-vacuum-gripper`.
- Size: 0.609 m tall, 71967 triangles, 367 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ufactory-xarm-6-vacuum-gripper/`](../../review/ufactory-xarm-6-vacuum-gripper/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
