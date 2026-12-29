# Unitree Robotics H2 3D model

**Model shown:** H2  
Interactive 3D, specs and sources: [Unitree Robotics H2 on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-h2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-h2) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Unitree Robotics (unitree_ros) |
| Published as | the manufacturer's own model files |
| Repository | [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros) at commit [`ed3803887b26`](https://github.com/unitreerobotics/unitree_ros/tree/ed3803887b2690d445b534084df0c50d7507d76a) |
| File | [`robots/h2_description/H2.urdf`](https://github.com/unitreerobotics/unitree_ros/blob/ed3803887b2690d445b534084df0c50d7507d76a/robots/h2_description/H2.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, leg, foot, head, arm, hand) for the 3D viewer; 31 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-h2--93094f0ffcdd.glb) (version `93094f0ffcdd`), or rebuild it with `python -m gri_models.build =unitree-h2`.
- Size: 1.832 m tall, 220000 triangles, 1094 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-h2/`](../../review/unitree-h2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
