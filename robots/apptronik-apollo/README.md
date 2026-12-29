# Apptronik Apollo 3D model

**Model shown:** Apollo  
Interactive 3D, specs and sources: [Apptronik Apollo on Global Robot Index](https://globalrobotindex.com/en/robots/apptronik-apollo#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/apptronik-apollo) · [all Apptronik robots](https://globalrobotindex.com/en/companies/apptronik) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Apptronik / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`apptronik_apollo/apptronik_apollo.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/apptronik_apollo/apptronik_apollo.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, head, arm, leg, foot) for the 3D viewer; 32 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/apptronik-apollo--7f93722c7716.glb) (version `7f93722c7716`), or rebuild it with `python -m gri_models.build =apptronik-apollo`.
- Size: 1.735 m tall, 220000 triangles, 1283 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/apptronik-apollo/`](../../review/apptronik-apollo/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
