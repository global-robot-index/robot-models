# Clearpath Robotics Husky A300 3D model

**Model shown:** Husky A300 — standard outdoor wheels, both bumpers and top plate  
Interactive 3D, specs and sources: [Clearpath Robotics Husky A300 on Global Robot Index](https://globalrobotindex.com/en/robots/clearpath-robotics-husky-a300#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/clearpath-robotics-husky-a300) · [all Clearpath Robotics robots](https://globalrobotindex.com/en/companies/clearpath-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Clearpath Robotics (geometry); GRI (assembly wrapper) |
| Published as | the manufacturer's own model files |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`33e1e1f5f4e5`](https://github.com/global-robot-index/robot-models/tree/33e1e1f5f4e5a510783a0bbb7fcd538edad3dc9f) |
| File | [`gri_models/sources/wrappers/clearpath_a300.urdf.xacro`](https://github.com/global-robot-index/robot-models/blob/33e1e1f5f4e5a510783a0bbb7fcd538edad3dc9f/gri_models/sources/wrappers/clearpath_a300.urdf.xacro) (Xacro) |
| Also uses | `clearpath_platform_description` from [clearpathrobotics/clearpath_common](https://github.com/clearpathrobotics/clearpath_common/tree/66fac2a24fb6a4de6ded310e415def115f0b258d/clearpath_platform_description) at `66fac2a24fb6` (BSD-3-Clause) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (body, wheel) for the 3D viewer; 4 documented joints kept.
- Xacro package clearpath_platform_description taken from https://github.com/clearpathrobotics/clearpath_common at 66fac2a24fb6
- Xacro package clearpath_sensors_description taken from https://github.com/clearpathrobotics/clearpath_common at 66fac2a24fb6
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the manufacturer’s standard four-outdoor-wheel configuration. Optional payloads, tracks, manipulators and alternative wheel configurations are not represented. The unscaled maker geometry measures about 990 × 698 × 381 mm; the manual lists 990 × 698 × 372 mm. The 9 mm height difference has not been corrected by scaling.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/clearpath-robotics-husky-a300--c275a3b2c384.glb) (version `c275a3b2c384`), or rebuild it with `python -m gri_models.build =clearpath-robotics-husky-a300`.
- Size: 0.381 m tall, 220000 triangles, 1071 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/clearpath-robotics-husky-a300/`](../../review/clearpath-robotics-husky-a300/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
