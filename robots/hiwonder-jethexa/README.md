# Hiwonder JetHexa 3D model

**Model shown:** JetHexa Advanced – Jetson Nano (ROS 1), G4 LiDAR and depth camera  
Interactive 3D, specs and sources: [Hiwonder JetHexa on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-jethexa#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-jethexa) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/JetHexa](https://github.com/Hiwonder/JetHexa) at commit [`a5f6dea5f4d0`](https://github.com/Hiwonder/JetHexa/tree/a5f6dea5f4d06ef2b0fabeef4f53c41a273b83c0) |
| File | [`jethexa_description/urdf/jethexa.urdf.xacro`](https://github.com/Hiwonder/JetHexa/blob/a5f6dea5f4d06ef2b0fabeef4f53c41a273b83c0/jethexa_description/urdf/jethexa.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 3 component groups (body, sensor, leg) for the 3D viewer; 0 documented joints kept.
- Motion: 20 joints are excluded from animation by the package motion filter, which animates only the joints it matches (head_pan_joint, head_tilt_joint, coxa_joint_RR, femur_joint_RR, tibia_joint_RR, coxa_joint_RM, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static exterior of the Jetson Nano ROS 1 Advanced kit with G4 LiDAR and a depth camera. The real robot has 18 leg joints (three per leg); the viewer holds them in the maker’s middle stance. The listed 430 × 400 × 226 mm and COIN-D6 or RPLIDAR C1 options refer to the 2027 kit. Leg spread and height vary with stance. Sensor covers, servos and fasteners are simplified. Individual camera lenses, the side connector bank, wiring, display content and loose accessories are omitted.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-jethexa--4a0325c09255.glb) (version `4a0325c09255`), or rebuild it with `python -m gri_models.build =hiwonder-jethexa`.
- Size: 0.233 m tall, 101414 triangles, 519 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-jethexa/`](../../review/hiwonder-jethexa/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
