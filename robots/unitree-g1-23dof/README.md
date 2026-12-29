# Unitree Robotics G1 3D model, configurator version

**Model shown:** G1 23-DoF (rev 1.0)  
An add-on version shown in the official configurator on [Unitree Robotics G1 on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-g1#configure) for: the base edition.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-g1) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Unitree Robotics (unitree_ros) |
| Published as | the manufacturer's own model files |
| Repository | [unitreerobotics/unitree_ros](https://github.com/unitreerobotics/unitree_ros) at commit [`ed3803887b26`](https://github.com/unitreerobotics/unitree_ros/tree/ed3803887b2690d445b534084df0c50d7507d76a) |
| File | [`robots/g1_description/g1_23dof_rev_1_0.urdf`](https://github.com/unitreerobotics/unitree_ros/blob/ed3803887b2690d445b534084df0c50d7507d76a/robots/g1_description/g1_23dof_rev_1_0.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, leg, foot, head, arm, hand) for the 3D viewer; 23 documented joints kept.
- Split 1 piece(s) of left_wrist_roll_rubber_hand into 'left_wrist_roll_rubber_hand (rubber hand)' (triangles beyond 0.12 m along the axis of left_wrist_roll_joint): forearm cover and rubber hand exported as one mesh
- Split 1 piece(s) of right_wrist_roll_rubber_hand into 'right_wrist_roll_rubber_hand (rubber hand)' (triangles beyond 0.12 m along the axis of right_wrist_roll_joint): forearm cover and rubber hand exported as one mesh
- Exploded view: Visual separation of the documented links, plus pieces GRI split out of a link for display: rubber hand (from left_wrist_roll_rubber_hand), rubber hand (from right_wrist_roll_rubber_hand); not a disassembly procedure.

**Known limitations:** The dark face visor is not part of the published model, so the face area appears open.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-g1-23dof--991a29a702ce.glb) (version `991a29a702ce`), or rebuild it with `python -m gri_models.build =unitree-g1-23dof`.
- Size: 1.323 m tall, 220000 triangles, 1092 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-g1-23dof/`](../../review/unitree-g1-23dof/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
