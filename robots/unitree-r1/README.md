# Unitree Robotics R1 3D model

**Model shown:** R1  
Interactive 3D, specs and sources: [Unitree Robotics R1 on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-r1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-r1) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Unitree Robotics (unitree_ros) |
| Published as | the manufacturer's own model files |
| Repository | [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros) at commit [`ed3803887b26`](https://github.com/unitreerobotics/unitree_ros/tree/ed3803887b2690d445b534084df0c50d7507d76a) |
| File | [`robots/r1_description/R1.urdf`](https://github.com/unitreerobotics/unitree_ros/blob/ed3803887b2690d445b534084df0c50d7507d76a/robots/r1_description/R1.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, leg, foot, arm, head) for the 3D viewer; 26 documented joints kept.
- Removed 18 faces of stray surfaces from camera_link (components of <= 8 faces): flat CAD construction planes in front of the face, not hardware
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-r1--35ea0d13a8f3.glb) (version `35ea0d13a8f3`), or rebuild it with `python -m gri_models.build =unitree-r1`.
- Size: 1.23 m tall, 220000 triangles, 1133 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-r1/`](../../review/unitree-r1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
