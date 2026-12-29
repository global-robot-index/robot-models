# Universal Robots UR10e 3D model

**Model shown:** UR10e  
Interactive 3D, specs and sources: [Universal Robots UR10e on Global Robot Index](https://globalrobotindex.com/en/robots/universal-robots-ur10e#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/universal-robots-ur10e) · [all Universal Robots robots](https://globalrobotindex.com/en/companies/universal-robots) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`universal_robots_ur10e/ur10e.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/universal_robots_ur10e/ur10e.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/universal-robots-ur10e--686c37620bff.glb) (version `686c37620bff`), or rebuild it with `python -m gri_models.build =universal-robots-ur10e`.
- Size: 0.853 m tall, 129619 triangles, 642 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/universal-robots-ur10e/`](../../review/universal-robots-ur10e/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
