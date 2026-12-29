# Boston Dynamics Spot 3D model

**Model shown:** Spot (no arm)  
Interactive 3D, specs and sources: [Boston Dynamics Spot on Global Robot Index](https://globalrobotindex.com/en/robots/boston-dynamics-spot#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/boston-dynamics-spot) · [all Boston Dynamics robots](https://globalrobotindex.com/en/companies/boston-dynamics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Google DeepMind (MJCF, from maker CAD) |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`boston_dynamics_spot/spot.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/boston_dynamics_spot/spot.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (body, leg) for the 3D viewer; 12 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/boston-dynamics-spot--a5df8d6eb871.glb) (version `a5df8d6eb871`), or rebuild it with `python -m gri_models.build =boston-dynamics-spot`.
- Size: 0.556 m tall, 127534 triangles, 678 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/boston-dynamics-spot/`](../../review/boston-dynamics-spot/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
