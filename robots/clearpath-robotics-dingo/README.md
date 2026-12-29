# Clearpath Robotics Dingo 3D model

**Model shown:** Dingo-O (DO100) — standard bare four-mecanum-wheel platform  
Interactive 3D, specs and sources: [Clearpath Robotics Dingo on Global Robot Index](https://globalrobotindex.com/en/robots/clearpath-robotics-dingo#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/clearpath-robotics-dingo) · [all Clearpath Robotics robots](https://globalrobotindex.com/en/companies/clearpath-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Clearpath Robotics (geometry); GRI (assembly wrapper) |
| Published as | the manufacturer's own model files |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`7b618453db74`](https://github.com/global-robot-index/robot-models/tree/7b618453db74dffd9503a78519327660e073b530) |
| File | [`gri_models/sources/wrappers/clearpath_do100.urdf.xacro`](https://github.com/global-robot-index/robot-models/blob/7b618453db74dffd9503a78519327660e073b530/gri_models/sources/wrappers/clearpath_do100.urdf.xacro) (Xacro) |
| Also uses | `clearpath_platform_description` from [clearpathrobotics/clearpath_common](https://github.com/clearpathrobotics/clearpath_common/tree/66fac2a24fb6a4de6ded310e415def115f0b258d/clearpath_platform_description) at `66fac2a24fb6` (BSD-3-Clause) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (body, wheel) for the 3D viewer; 4 documented joints kept.
- Xacro package clearpath_platform_description taken from https://github.com/clearpathrobotics/clearpath_common at 66fac2a24fb6
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the standard bare Dingo-O omnidirectional platform, not Dingo-D. Optional sensor, navigation, manipulation and charging packages are not fitted. The source model also omits the upright antennas visible in the manufacturer’s overall product rendering. Unscaled maker geometry is approximately 686.34 × 517.16 × 111.25 mm, versus the maker’s 686 × 517 × 114 mm specification. The approximately 2.75 mm height difference is retained.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/clearpath-robotics-dingo--32778ec9ae8c.glb) (version `32778ec9ae8c`), or rebuild it with `python -m gri_models.build =clearpath-robotics-dingo`.
- Size: 0.111 m tall, 220000 triangles, 1070 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/clearpath-robotics-dingo/`](../../review/clearpath-robotics-dingo/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
