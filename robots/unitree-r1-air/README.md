# Unitree Robotics R1 3D model, configurator version

**Model shown:** R1 AIR (Unitree model file R1_AIR: 20 joints, 4-DoF arms, no waist or head joints)  
An add-on version shown in the official configurator on [Unitree Robotics R1 on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-r1#configure) for: edition air.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-r1) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Unitree Robotics (unitree_ros) |
| Published as | the manufacturer's own model files |
| Repository | [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros) at commit [`ed3803887b26`](https://github.com/unitreerobotics/unitree_ros/tree/ed3803887b2690d445b534084df0c50d7507d76a) |
| File | [`robots/r1_air_description/R1_AIR.urdf`](https://github.com/unitreerobotics/unitree_ros/blob/ed3803887b2690d445b534084df0c50d7507d76a/robots/r1_air_description/R1_AIR.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, head, leg, foot, arm) for the 3D viewer; 20 documented joints kept.
- Split 460 piece(s) of pelvis_link into 'pelvis_link (head)' (connected components above 0.32 m in the link frame)
- Exploded view: Visual separation of the documented links, plus pieces GRI split out of a link for display: head (from pelvis_link); not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-r1-air--2e936640c364.glb) (version `2e936640c364`), or rebuild it with `python -m gri_models.build =unitree-r1-air`.
- Size: 1.23 m tall, 220000 triangles, 1181 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-r1-air/`](../../review/unitree-r1-air/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
