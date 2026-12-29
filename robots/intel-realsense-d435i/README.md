# Intel RealSense D435i 3D model

**Model shown:** RealSense D435i — exterior camera model, no articulation  
Interactive 3D, specs and sources: [Intel RealSense D435i on Global Robot Index](https://globalrobotindex.com/en/robots/intel-realsense-d435i#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/intel-realsense-d435i) · [all Intel RealSense robots](https://globalrobotindex.com/en/companies/intel-realsense) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Intel / Binit Shah / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`79a68d43c43b`](https://github.com/google-deepmind/mujoco_menagerie/tree/79a68d43c43bf2a2b281495be4c0fe7759506db2) |
| File | [`realsense_d435i/d435i.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/79a68d43c43bf2a2b281495be4c0fe7759506db2/realsense_d435i/d435i.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Exterior camera model derived from Intel RealSense geometry. No moving joints, internal electronics or optical performance are represented.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/intel-realsense-d435i--1cf5ebf489e8.glb) (version `1cf5ebf489e8`), or rebuild it with `python -m gri_models.build =intel-realsense-d435i`.
- Size: 0.025 m tall, 208463 triangles, 1326 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/intel-realsense-d435i/`](../../review/intel-realsense-d435i/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
