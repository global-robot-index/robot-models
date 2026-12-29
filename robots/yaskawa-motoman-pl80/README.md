# Yaskawa Motoman PL80 3D model

**Model shown:** PL80 YR-1-05VX80-A00 — static exterior; articulation disabled  
Interactive 3D, specs and sources: [Yaskawa Motoman PL80 on Global Robot Index](https://globalrobotindex.com/en/robots/yaskawa-motoman-pl80#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/yaskawa-motoman-pl80) · [all Yaskawa Motoman robots](https://globalrobotindex.com/en/companies/yaskawa-motoman) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Jimmy McElwain (model-package contribution); Yaskawa-Global repository contributors |
| Published as | a community model |
| Repository | [Yaskawa-Global/motoman_ros2_support_packages](https://github.com/Yaskawa-Global/motoman_ros2_support_packages) at commit [`d0c9667fec4f`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/tree/d0c9667fec4f03ff2c8b64312366e051f2a4ebbf) |
| File | [`motoman_pl80_support/urdf/pl80.xacro`](https://github.com/Yaskawa-Global/motoman_ros2_support_packages/blob/d0c9667fec4f03ff2c8b64312366e051f2a4ebbf/motoman_pl80_support/urdf/pl80.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/base_link.dae -> base_link.dae
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/link_1.dae -> link_1.dae
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/link_2.dae -> link_2.dae
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/link_3.dae -> link_3.dae
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/link_4.dae -> link_4.dae
- Mesh path corrected: package://motoman_pl80_support/meshes/visual/link_5.dae -> link_5.dae
- Motion: 5 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint_1, joint_2, joint_3, joint_4, joint_5)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static exterior only: joint animation, exploded view and internals are disabled. The physical robot has 5 controlled axes. Derived from an unmerged community contribution; not manufacturer approval. Source motion limits and automatic flange-orientation coupling remain unresolved; this is not a verified kinematic simulation.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/yaskawa-motoman-pl80--e9c03e14cf60.glb) (version `e9c03e14cf60`), or rebuild it with `python -m gri_models.build =yaskawa-motoman-pl80`.
- Size: 1.811 m tall, 38358 triangles, 217 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/yaskawa-motoman-pl80/`](../../review/yaskawa-motoman-pl80/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
