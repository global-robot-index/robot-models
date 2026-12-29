# Dobot MG400 3D model

**Model shown:** MG400 (Dobot model file mg400_description)  
Interactive 3D, specs and sources: [Dobot MG400 on Global Robot Index](https://globalrobotindex.com/en/robots/dobot-mg400#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dobot-mg400) · [all Dobot robots](https://globalrobotindex.com/en/companies/dobot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Dobot (MG400_ROS) |
| Published as | the manufacturer's own model files |
| Repository | [Dobot-Arm/MG400_ROS](https://github.com/Dobot-Arm/MG400_ROS) at commit [`2bcf6a988311`](https://github.com/Dobot-Arm/MG400_ROS/tree/2bcf6a988311096a6096a2dc4de60dc76f72e80e) |
| File | [`mg400_description/urdf/mg400_description.urdf`](https://github.com/Dobot-Arm/MG400_ROS/blob/2bcf6a988311096a6096a2dc4de60dc76f72e80e/mg400_description/urdf/mg400_description.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, wrist) for the 3D viewer; 9 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Dobot's MG400 model ends in a plain shaft: the round tool flange of the real arm is not part of it.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dobot-mg400--8647d98108e9.glb) (version `8647d98108e9`), or rebuild it with `python -m gri_models.build =dobot-mg400`.
- Size: 0.46 m tall, 78684 triangles, 385 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dobot-mg400/`](../../review/dobot-mg400/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
