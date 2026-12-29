# Fourier N1 3D model

**Model shown:** N1  
Interactive 3D, specs and sources: [Fourier N1 on Global Robot Index](https://globalrobotindex.com/en/robots/fourier-n1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fourier-n1) · [all Fourier robots](https://globalrobotindex.com/en/companies/fourier) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Fourier / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`fourier_n1/n1.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/fourier_n1/n1.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, leg, foot, head, arm, hand) for the 3D viewer; 23 documented joints kept.
- Split 2 piece(s) of torso_link into 'torso_link (head shell)' (connected components above 0.055 m in the link frame)
- Exploded view: Visual separation of the documented links, plus pieces GRI split out of a link for display: head shell (from torso_link); not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/fourier-n1--adc16a975a42.glb) (version `adc16a975a42`), or rebuild it with `python -m gri_models.build =fourier-n1`.
- Size: 1.241 m tall, 220000 triangles, 1107 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fourier-n1/`](../../review/fourier-n1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
