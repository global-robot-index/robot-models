# Yaskawa Motoman MotoMini 3D model

**Model shown:** MotoMINI (Yaskawa model file "motomini")  
Interactive 3D, specs and sources: [Yaskawa Motoman MotoMini on Global Robot Index](https://globalrobotindex.com/en/robots/yaskawa-motoman-motomini#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/yaskawa-motoman-motomini) · [all Yaskawa Motoman robots](https://globalrobotindex.com/en/companies/yaskawa-motoman) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Yaskawa (motoman_ros2_support_packages) |
| Published as | the manufacturer's own model files |
| Repository | [Yaskawa-Global/motoman_ros2_support_packages](https://github.com/Yaskawa-Global/motoman_ros2_support_packages) at commit [`a77f186048bd`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/tree/a77f186048bd3c35fc3bb5142f9d9270dbebe69f) |
| File | [`motoman_motomini_support/urdf/motomini.xacro`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/blob/a77f186048bd3c35fc3bb5142f9d9270dbebe69f/motoman_motomini_support/urdf/motomini.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/yaskawa-motoman-motomini--29074cc8d8e1.glb) (version `29074cc8d8e1`), or rebuild it with `python -m gri_models.build =yaskawa-motoman-motomini`.
- Size: 0.394 m tall, 18910 triangles, 104 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/yaskawa-motoman-motomini/`](../../review/yaskawa-motoman-motomini/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
