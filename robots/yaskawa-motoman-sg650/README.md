# Yaskawa Motoman SG650 3D model

**Model shown:** SG650 YR-1-04SX650-A00 — static exterior; articulation disabled  
Interactive 3D, specs and sources: [Yaskawa Motoman SG650 on Global Robot Index](https://globalrobotindex.com/en/robots/yaskawa-motoman-sg650#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/yaskawa-motoman-sg650) · [all Yaskawa Motoman robots](https://globalrobotindex.com/en/companies/yaskawa-motoman) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Jimmy McElwain (model-package contribution); Yaskawa-Global repository contributors |
| Published as | a community model |
| Repository | [Yaskawa-Global/motoman_ros2_support_packages](https://github.com/Yaskawa-Global/motoman_ros2_support_packages) at commit [`3d8bb4d5f57b`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/tree/3d8bb4d5f57bf966b516e4253ff9d68ff1e18019) |
| File | [`motoman_sg650_support/urdf/sg650.xacro`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/blob/3d8bb4d5f57bf966b516e4253ff9d68ff1e18019/motoman_sg650_support/urdf/sg650.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Motion: 4 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint_1, joint_2, joint_3, joint_4)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static exterior only: joint animation, exploded view and internals are disabled. The physical robot has 4 controlled axes. Derived from an unmerged community contribution; not manufacturer approval. Draft source has visual geometry only, without collision meshes. A reviewer questioned the SG400 base-frame offset; SG650 placement has not been independently verified here. This is not a verified kinematic simulation.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/yaskawa-motoman-sg650--c5d1c6f85a0b.glb) (version `c5d1c6f85a0b`), or rebuild it with `python -m gri_models.build =yaskawa-motoman-sg650`.
- Size: 0.654 m tall, 16448 triangles, 91 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/yaskawa-motoman-sg650/`](../../review/yaskawa-motoman-sg650/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
