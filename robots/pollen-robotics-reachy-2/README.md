# Pollen Reachy 2 3D model

**Model shown:** Reachy 2 — Pollen Robotics simulation model  
Interactive 3D, specs and sources: [Pollen Reachy 2 on Global Robot Index](https://globalrobotindex.com/en/robots/pollen-robotics-reachy-2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pollen-robotics-reachy-2) · [all Pollen robots](https://globalrobotindex.com/en/companies/pollen-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Pollen Robotics |
| Published as | the manufacturer's own model files |
| Repository | [pollen-robotics/reachy2_mujoco](https://github.com/pollen-robotics/reachy2_mujoco) at commit [`f6d8284e812d`](https://github.com/pollen-robotics/reachy2_mujoco/tree/f6d8284e812d3b96b557e2e844d55bd09d6e3ee6) |
| File | [`reachy2_mujoco/description/modified_urdf/reachy2.urdf`](https://github.com/pollen-robotics/reachy2_mujoco/blob/f6d8284e812d3b96b557e2e844d55bd09d6e3ee6/reachy2_mujoco/description/modified_urdf/reachy2.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, torso, head, arm, gripper) for the 3D viewer; 34 documented joints kept.
- Mimic chains flattened to actuated leaders: r_hand_finger_proximal_mimic, l_hand_finger_proximal_mimic
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/pollen-robotics-reachy-2--b8a0e92f33e5.glb) (version `b8a0e92f33e5`), or rebuild it with `python -m gri_models.build =pollen-robotics-reachy-2`.
- Size: 1.42 m tall, 220000 triangles, 1441 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pollen-robotics-reachy-2/`](../../review/pollen-robotics-reachy-2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
