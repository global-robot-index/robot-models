# ABB Robotics GoFa (CRB 15000) 3D model

**Model shown:** GoFa CRB 15000-5/0.95 (ROS-Industrial model file "crb15000_5_95")  
Interactive 3D, specs and sources: [ABB Robotics GoFa (CRB 15000) on Global Robot Index](https://globalrobotindex.com/en/robots/abb-robotics-gofa-crb-15000#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/abb-robotics-gofa-crb-15000) · [all ABB Robotics robots](https://globalrobotindex.com/en/companies/abb-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | ROS-Industrial (abb_crb15000_support) |
| Published as | a community model |
| Repository | [ros-industrial/abb](https://github.com/ros-industrial/abb) at commit [`45f4769d826c`](https://github.com/ros-industrial/abb/tree/45f4769d826cf3ac62a65495f2db67b78b0c81df) |
| File | [`abb_crb15000_support/urdf/crb15000_5_95.xacro`](https://github.com/ros-industrial/abb/blob/45f4769d826cf3ac62a65495f2db67b78b0c81df/abb_crb15000_support/urdf/crb15000_5_95.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** ABB builds GoFa in several payload and reach versions; this model shows the CRB 15000-5/0.95, whose figures this listing gives.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/abb-robotics-gofa-crb-15000--bdde2a685270.glb) (version `bdde2a685270`), or rebuild it with `python -m gri_models.build =abb-robotics-gofa-crb-15000`.
- Size: 0.952 m tall, 52539 triangles, 307 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/abb-robotics-gofa-crb-15000/`](../../review/abb-robotics-gofa-crb-15000/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
