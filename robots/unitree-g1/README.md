# Unitree Robotics G1 3D model

**Model shown:** G1 29-DoF with 3-finger hands  
Interactive 3D, specs and sources: [Unitree Robotics G1 on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-g1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-g1) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`unitree_g1/g1_with_hands.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/unitree_g1/g1_with_hands.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, leg, foot, arm, hand) for the 3D viewer; 43 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The dark face visor is not part of the published model, so the face area appears open.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-g1--f9a3d3993be3.glb) (version `f9a3d3993be3`), or rebuild it with `python -m gri_models.build =unitree-g1`.
- Size: 1.323 m tall, 220000 triangles, 1128 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-g1/`](../../review/unitree-g1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
