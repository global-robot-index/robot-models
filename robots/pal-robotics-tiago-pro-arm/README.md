# PAL Robotics TIAGo Pro Arm 3D model

**Model shown:** TIAGo Pro Arm, spherical wrist, without end effector (PAL model "pal_sea_arm", standalone version)  
Interactive 3D, specs and sources: [PAL Robotics TIAGo Pro Arm on Global Robot Index](https://globalrobotindex.com/en/robots/pal-robotics-tiago-pro-arm#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pal-robotics-tiago-pro-arm) · [all PAL Robotics robots](https://globalrobotindex.com/en/companies/pal-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | PAL Robotics (pal_sea_arm) |
| Published as | the manufacturer's own model files |
| Repository | [pal-robotics/pal_sea_arm](https://github.com/pal-robotics/pal_sea_arm) at commit [`47558dd9cb16`](https://github.com/pal-robotics/pal_sea_arm/tree/47558dd9cb16b7783a83b8d57acbefb4811facbd) |
| File | [`pal_sea_arm_description/robots/pal_sea_arm.urdf.xacro`](https://github.com/pal-robotics/pal_sea_arm/blob/47558dd9cb16b7783a83b8d57acbefb4811facbd/pal_sea_arm_description/robots/pal_sea_arm.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Xacro package pal_urdf_utils taken from https://github.com/pal-robotics/pal_urdf_utils at f5871001173e
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** PAL's arm description marks where the quick tool changer sits but does not draw it, so the flange is shown without it.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/pal-robotics-tiago-pro-arm--a267bd58dd35.glb) (version `a267bd58dd35`), or rebuild it with `python -m gri_models.build =pal-robotics-tiago-pro-arm`.
- Size: 1.05 m tall, 208681 triangles, 1089 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pal-robotics-tiago-pro-arm/`](../../review/pal-robotics-tiago-pro-arm/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
