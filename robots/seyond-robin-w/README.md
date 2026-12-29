# Seyond ROBIN W 3D model

**Model shown:** ROBIN W — static exterior with connector; hardware revision unmarked  
Interactive 3D, specs and sources: [Seyond ROBIN W on Global Robot Index](https://globalrobotindex.com/en/robots/seyond-robin-w#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/seyond-robin-w) · [all Seyond robots](https://globalrobotindex.com/en/companies/seyond) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Clearpath Robotics (sensor description); GRI (macro invocation only) |
| Published as | a research lab model |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`23ffb71a4af4`](https://github.com/global-robot-index/robot-models/tree/23ffb71a4af44c4a7e44d3117f8c41bb9ad2ecdb) |
| File | [`review/seyond-robin-w/sources/robin_w.urdf.xacro`](https://github.com/global-robot-index/robot-models/blob/23ffb71a4af44c4a7e44d3117f8c41bb9ad2ecdb/review/seyond-robin-w/sources/robin_w.urdf.xacro) (Xacro) |
| Also uses | `clearpath_sensors_description` from [clearpathrobotics/clearpath_common](https://github.com/clearpathrobotics/clearpath_common/tree/93f398c056b501a80f5ba0c623b7a8af9d9c38be/clearpath_sensors_description) at `93f398c056b5` (BSD-3-Clause) |
| Licence | Apache-2.0 AND BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (sensor) for the 3D viewer; 0 documented joints kept.
- Xacro package clearpath_sensors_description taken from https://github.com/clearpathrobotics/clearpath_common at 93f398c056b5
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static exterior with connector; no animation, exploded view or internals. Approximate uniform grey, absent textures and labels; hardware revision unmarked. The 124.8 mm connector-inclusive depth differs from the 106.7 mm nominal body depth. Not a simulation or optical-system model.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/seyond-robin-w--b7f4dda324ce.glb) (version `b7f4dda324ce`), or rebuild it with `python -m gri_models.build =seyond-robin-w`.
- Size: 0.085 m tall, 173872 triangles, 826 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/seyond-robin-w/`](../../review/seyond-robin-w/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
