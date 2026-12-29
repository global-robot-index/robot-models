# Robotiq Hand-E 3D model

**Model shown:** Hand-E, 50 mm stroke (Robotiq model file "robotiq_hand_e_gripper")  
Interactive 3D, specs and sources: [Robotiq Hand-E on Global Robot Index](https://globalrobotindex.com/en/robots/robotiq-hand-e#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotiq-hand-e) · [all Robotiq robots](https://globalrobotindex.com/en/companies/robotiq) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Robotiq (robotiq-ros) |
| Published as | the manufacturer's own model files |
| Repository | [robotiq/robotiq-ros](https://github.com/robotiq/robotiq-ros) at commit [`2aa9724d6f74`](https://github.com/robotiq/robotiq-ros/tree/2aa9724d6f74a24595ae1eadd9eae0176d447966) |
| File | [`grippers/robotiq_description/urdf/robotiq_hand_e_gripper.urdf.xacro`](https://github.com/robotiq/robotiq-ros/blob/2aa9724d6f74a24595ae1eadd9eae0176d447966/grippers/robotiq_description/urdf/robotiq_hand_e_gripper.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (palm, fingers) for the 3D viewer; 2 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robotiq-hand-e--ec88d13b2fd2.glb) (version `ec88d13b2fd2`), or rebuild it with `python -m gri_models.build =robotiq-hand-e`.
- Size: 0.152 m tall, 17892 triangles, 99 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotiq-hand-e/`](../../review/robotiq-hand-e/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
