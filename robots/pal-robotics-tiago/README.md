# PAL Robotics TIAGo 3D model

**Model shown:** TIAGo  
Interactive 3D, specs and sources: [PAL Robotics TIAGo on Global Robot Index](https://globalrobotindex.com/en/robots/pal-robotics-tiago#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pal-robotics-tiago) · [all PAL Robotics robots](https://globalrobotindex.com/en/companies/pal-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | PAL Robotics / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`pal_tiago/tiago.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/pal_tiago/tiago.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, torso, head, arm, gripper) for the 3D viewer; 22 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/pal-robotics-tiago--169796141cd5.glb) (version `169796141cd5`), or rebuild it with `python -m gri_models.build =pal-robotics-tiago`.
- Size: 1.112 m tall, 122701 triangles, 614 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pal-robotics-tiago/`](../../review/pal-robotics-tiago/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
