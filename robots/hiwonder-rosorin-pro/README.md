# Hiwonder ROSOrin Pro 3D model

**Model shown:** ROSOrin Pro – Mecanum base with arm and parallel gripper  
Interactive 3D, specs and sources: [Hiwonder ROSOrin Pro on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-rosorin-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-rosorin-pro) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/ROSOrin-Pro](https://github.com/Hiwonder/ROSOrin-Pro) at commit [`c155130387f1`](https://github.com/Hiwonder/ROSOrin-Pro/tree/c155130387f187982d606b6debc2a03d39451b76) |
| File | [`ROS2/src_ros2/src/simulations/rosorin_description/urdf/pro/rosorinpro.xacro`](https://github.com/Hiwonder/ROSOrin-Pro/blob/c155130387f187982d606b6debc2a03d39451b76/ROS2/src_ros2/src/simulations/rosorin_description/urdf/pro/rosorinpro.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, sensor, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Xacro environment properties fixed for this variant: {'MACHINE_TYPE': 'ROSOrin_Mecanum_Pro', 'LIDAR_TYPE': 'SCLIDAR'}
- Colours: source colours replaced by one neutral finish [0.68, 0.72, 0.76, 1]
- Colours: one main colour per part as shown in the maker's photo for lidar_frame, camera_link, gripper_link, l_link, r_link, l_in_link, l_out_link, r_in_link, r_out_link
- Motion: 11 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint1, joint2, joint3, joint4, joint5, l_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The Mecanum Pro with the arm upright, rather than folded as in the photo. The four wheels and display are part of one chassis mesh. The scanner housing is generic. The arm pedestal, depth camera, gripper, screen, ports, connectors, fasteners and surfaces are simplified, with no wiring or markings. The colours are illustrative. This static view does not identify the installed electronics or simulate driving, grasping or sensing.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-rosorin-pro--1b6a784905d7.glb) (version `1b6a784905d7`), or rebuild it with `python -m gri_models.build =hiwonder-rosorin-pro`.
- Size: 0.545 m tall, 209666 triangles, 1067 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-rosorin-pro/`](../../review/hiwonder-rosorin-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
