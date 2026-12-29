# KUKA LBR iiwa 7 R800 3D model

**Model shown:** LBR iiwa 7 R800  
Interactive 3D, specs and sources: [KUKA LBR iiwa 7 R800 on Global Robot Index](https://globalrobotindex.com/en/robots/kuka-lbr-iiwa-7-r800#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kuka-lbr-iiwa-7-r800) · [all KUKA robots](https://globalrobotindex.com/en/companies/kuka) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | facebookresearch/differentiable-robot-model |
| Published as | a community model |
| Repository | [facebookresearch/differentiable-robot-model](https://github.com/facebookresearch/differentiable-robot-model) at commit [`d7bd1b3b8ef1`](https://github.com/facebookresearch/differentiable-robot-model/tree/d7bd1b3b8ef1d6dabe9b68474a622185c510e112) |
| File | [`diff_robot_data/kuka_iiwa/urdf/iiwa7.urdf`](https://github.com/facebookresearch/differentiable-robot-model/blob/d7bd1b3b8ef1d6dabe9b68474a622185c510e112/diff_robot_data/kuka_iiwa/urdf/iiwa7.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kuka-lbr-iiwa-7-r800--d38cf23747d6.glb) (version `d38cf23747d6`), or rebuild it with `python -m gri_models.build =kuka-lbr-iiwa-7-r800`.
- Size: 0.691 m tall, 189134 triangles, 937 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kuka-lbr-iiwa-7-r800/`](../../review/kuka-lbr-iiwa-7-r800/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
