# ABB Robotics IRB 6700 3D model

**Model shown:** IRB 6700-235/2.65 (ROS-Industrial model file "irb6700_235_265")  
Interactive 3D, specs and sources: [ABB Robotics IRB 6700 on Global Robot Index](https://globalrobotindex.com/en/robots/abb-irb-6700#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/abb-irb-6700) · [all ABB Robotics robots](https://globalrobotindex.com/en/companies/abb-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | ROS-Industrial (abb_irb6700_support) |
| Published as | a community model |
| Repository | [ros-industrial/abb](https://github.com/ros-industrial/abb) at commit [`45f4769d826c`](https://github.com/ros-industrial/abb/tree/45f4769d826cf3ac62a65495f2db67b78b0c81df) |
| File | [`abb_irb6700_support/urdf/irb6700_235_265.xacro`](https://github.com/ros-industrial/abb/blob/45f4769d826cf3ac62a65495f2db67b78b0c81df/abb_irb6700_support/urdf/irb6700_235_265.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 8 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** ABB builds the IRB 6700 in several payload and reach versions; this model shows the IRB 6700-235/2.65, so its size can differ from the figures listed for the family.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/abb-irb-6700--4690a2ef4883.glb) (version `4690a2ef4883`), or rebuild it with `python -m gri_models.build =abb-irb-6700`.
- Size: 2.3 m tall, 61203 triangles, 308 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/abb-irb-6700/`](../../review/abb-irb-6700/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
