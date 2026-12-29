# Intel RealSense D435 3D model

**Model shown:** RealSense D435 — exterior camera model, no articulation  
Interactive 3D, specs and sources: [Intel RealSense D435 on Global Robot Index](https://globalrobotindex.com/en/robots/intel-realsense-d435#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/intel-realsense-d435) · [all Intel RealSense robots](https://globalrobotindex.com/en/companies/intel-realsense) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Intel / RealSense |
| Published as | the manufacturer's own model files |
| Repository | [realsenseai/realsense-ros](https://github.com/realsenseai/realsense-ros) at commit [`960306819f45`](https://github.com/realsenseai/realsense-ros/tree/960306819f45006ca3f903aa046bed32c509679a) |
| File | [`realsense2_description/urdf/test_d435_camera.urdf.xacro`](https://github.com/realsenseai/realsense-ros/blob/960306819f45006ca3f903aa046bed32c509679a/realsense2_description/urdf/test_d435_camera.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Official exterior camera geometry. No moving joints, internal electronics or optical performance are represented.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/intel-realsense-d435--21029bfbbad1.glb) (version `21029bfbbad1`), or rebuild it with `python -m gri_models.build =intel-realsense-d435`.
- Size: 0.025 m tall, 220000 triangles, 1280 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/intel-realsense-d435/`](../../review/intel-realsense-d435/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
