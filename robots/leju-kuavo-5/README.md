# Leju KUAVO 5 3D model

**Model shown:** KUAVO 5 Advanced Edition with two-finger grippers (Leju model file "biped_s200055", body revision 5.5)  
Interactive 3D, specs and sources: [Leju KUAVO 5 on Global Robot Index](https://globalrobotindex.com/en/robots/leju-kuavo-5#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/leju-kuavo-5) · [all Leju robots](https://globalrobotindex.com/en/companies/leju) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Leju Robotics (kuavo-ros-opensource) |
| Published as | the manufacturer's own model files |
| Repository | [LejuRobotics/kuavo-ros-opensource](https://github.com/LejuRobotics/kuavo-ros-opensource) at commit [`44e6b4b5be5c`](https://github.com/LejuRobotics/kuavo-ros-opensource/tree/44e6b4b5be5cc194fd62c596524b2b90e52008d6) |
| File | [`src/kuavo_assets/models/biped_s200055/urdf/biped_s200055.urdf`](https://github.com/LejuRobotics/kuavo-ros-opensource/blob/44e6b4b5be5cc194fd62c596524b2b90e52008d6/src/kuavo_assets/models/biped_s200055/urdf/biped_s200055.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, leg, arm, hand, head) for the 3D viewer; 37 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Leju publishes model files for several KUAVO 5 body revisions; this model uses revision 5.5 with the two-finger grippers, which may differ in details from the robot you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/leju-kuavo-5--20f2e6533799.glb) (version `20f2e6533799`), or rebuild it with `python -m gri_models.build =leju-kuavo-5`.
- Size: 1.714 m tall, 220000 triangles, 1124 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/leju-kuavo-5/`](../../review/leju-kuavo-5/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
