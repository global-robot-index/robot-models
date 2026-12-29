# Kinova Gen3 3D model

**Model shown:** Gen3 7-DoF with the vision module  
Interactive 3D, specs and sources: [Kinova Gen3 on Global Robot Index](https://globalrobotindex.com/en/robots/kinova-gen3#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kinova-gen3) · [all Kinova robots](https://globalrobotindex.com/en/companies/kinova) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`kinova_gen3/gen3.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/kinova_gen3/gen3.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kinova-gen3--e56d3881e302.glb) (version `e56d3881e302`), or rebuild it with `python -m gri_models.build =kinova-gen3`.
- Size: 0.737 m tall, 86948 triangles, 447 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kinova-gen3/`](../../review/kinova-gen3/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
