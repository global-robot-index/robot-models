# Franka Robotics Franka Research 3 3D model

**Model shown:** FR3  
Interactive 3D, specs and sources: [Franka Robotics Franka Research 3 on Global Robot Index](https://globalrobotindex.com/en/robots/franka-robotics-franka-research-3#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/franka-robotics-franka-research-3) · [all Franka Robotics robots](https://globalrobotindex.com/en/companies/franka-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Franka Robotics / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`franka_fr3/fr3.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/franka_fr3/fr3.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Franka publishes model files for three FR3 arm revisions with subtle differences (fr3, fr3v2 and fr3v2_1); this model uses the first, fr3, which may differ in details from the arm you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/franka-robotics-franka-research-3--5c5f73819dfd.glb) (version `5c5f73819dfd`), or rebuild it with `python -m gri_models.build =franka-robotics-franka-research-3`.
- Size: 0.813 m tall, 220000 triangles, 1074 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/franka-robotics-franka-research-3/`](../../review/franka-robotics-franka-research-3/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
