# ABB Robotics IRB 2600 3D model

**Model shown:** IRB 2600-12/1.85 (12 kg, 1.85 m; explicit family representative)  
Interactive 3D, specs and sources: [ABB Robotics IRB 2600 on Global Robot Index](https://globalrobotindex.com/en/robots/abb-irb-2600#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/abb-irb-2600) · [all ABB Robotics robots](https://globalrobotindex.com/en/companies/abb-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | ROS-Industrial community; Gonzalo Casas (PR229 flange-scale correction) |
| Published as | a community model |
| Repository | [gonzalocasas/abb](https://github.com/gonzalocasas/abb) at commit [`157c1bd0e678`](https://github.com/gonzalocasas/abb/tree/157c1bd0e678017814e4929538450fd6be5535ad) |
| File | [`abb_irb2600_support/urdf/irb2600_12_185.xacro`](https://github.com/gonzalocasas/abb/blob/157c1bd0e678017814e4929538450fd6be5535ad/abb_irb2600_support/urdf/irb2600_12_185.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** This family listing combines maxima from different variants. This model specifically shows the standard IRB 2600-12/1.85: 12 kg payload and 1.85 m reach, not a 20 kg / 1.85 m robot, Type C, IRB 2600ID or FoundryPlus2. Community description from an unmerged ROS-Industrial contribution, not an ABB-approved model. The corrected tool flange is 63 mm in diameter. Exterior link geometry only; no controller, tooling or internal mechanisms. Joint motion shows standard floor-mounted ranges only; wall/tilt mounting restrictions and extended multi-turn options are not modelled. Source effort values are placeholders, not torque ratings.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/abb-irb-2600--d0de26498003.glb) (version `d0de26498003`), or rebuild it with `python -m gri_models.build =abb-irb-2600`.
- Size: 1.582 m tall, 58974 triangles, 304 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/abb-irb-2600/`](../../review/abb-irb-2600/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
