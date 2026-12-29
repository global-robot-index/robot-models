# Dobot CR16 3D model

**Model shown:** CR16 — maker bare six-axis arm (not CR16A or CR16LA)  
Interactive 3D, specs and sources: [Dobot CR16 on Global Robot Index](https://globalrobotindex.com/en/robots/dobot-cr16#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dobot-cr16) · [all Dobot robots](https://globalrobotindex.com/en/companies/dobot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Dobot (DOBOT_6Axis_ROS2_V4) |
| Published as | the manufacturer's own model files |
| Repository | [Dobot-Arm/DOBOT_6Axis_ROS2_V4](https://github.com/Dobot-Arm/DOBOT_6Axis_ROS2_V4) at commit [`7807ef8fb31e`](https://github.com/Dobot-Arm/DOBOT_6Axis_ROS2_V4/tree/7807ef8fb31e8f86a76cd474a4a9cddffef6eca9) |
| File | [`dobot_rviz/urdf/cr16_robot.urdf`](https://github.com/Dobot-Arm/DOBOT_6Axis_ROS2_V4/blob/7807ef8fb31e8f86a76cd474a4a9cddffef6eca9/dobot_rviz/urdf/cr16_robot.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the bare CR16 arm, not CR16A or CR16LA. Controller, cables, optional SafeSkin and end-effector tooling are not represented. Unscaled zero-pose geometry measures approximately 231.8 × 395.0 × 1231.8 mm; the maker drawing gives 1223 mm upright height. The source terminal joint offset is 108.4 mm versus 111.4 mm in the drawing. These differences have not been corrected. Source J3 limits are approximately ±163.9°, versus the maker’s ±160°. Source velocity limits are approximately 179.9°/s for J1–J2 and 222.9°/s for J3–J6, versus the maker’s 120°/s and 180°/s. Simulation limits are retained and are not physical operating specifications.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dobot-cr16--0b20be80d2c0.glb) (version `0b20be80d2c0`), or rebuild it with `python -m gri_models.build =dobot-cr16`.
- Size: 1.232 m tall, 65596 triangles, 328 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dobot-cr16/`](../../review/dobot-cr16/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
