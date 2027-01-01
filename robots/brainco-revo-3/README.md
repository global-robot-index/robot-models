# BrainCo Revo 3 3D model

**Model shown:** Revo 3 U21 – 21-axis Basic right hand (UBR1)  
Interactive 3D, specs and sources: [BrainCo Revo 3 on Global Robot Index](https://globalrobotindex.com/en/robots/brainco-revo-3#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/brainco-revo-3) · [all BrainCo robots](https://globalrobotindex.com/en/companies/brainco) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | BrainCo |
| Published as | the manufacturer's own model files |
| Repository | [BrainCoTech/brainco-description](https://github.com/BrainCoTech/brainco-description) at commit [`e85cf1f7bb59`](https://github.com/BrainCoTech/brainco-description/tree/e85cf1f7bb593551fca5152f4241b59edcda6b59) |
| File | [`revo3_system/urdf/revo3_right.urdf`](https://github.com/BrainCoTech/brainco-description/blob/e85cf1f7bb593551fca5152f4241b59edcda6b59/revo3_system/urdf/revo3_right.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, fingers, thumb) for the 3D viewer; 0 documented joints kept.
- Colours: one main colour per part as shown in the maker's photo for right_palm_led_link
- Motion: 21 joints are excluded from animation by the package motion filter, which animates only the joints it matches (right_middle_MPR_joint, right_middle_MCP_joint, right_middle_PIP_joint, right_middle_DIP_joint, right_thumb_CMP_joint, right_thumb_CMR_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The 21-axis Basic right hand, with the thumb spread and the 15 mm wrist interface included. The circular indicator is unlit. The finish, wrist fasteners and small details are simplified. The covers do not imply tactile sensing. This static view does not show grip force, motion or payload.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/brainco-revo-3--3e8fe633f1de.glb) (version `3e8fe633f1de`), or rebuild it with `python -m gri_models.build =brainco-revo-3`.
- Size: 0.231 m tall, 220000 triangles, 1186 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/brainco-revo-3/`](../../review/brainco-revo-3/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
