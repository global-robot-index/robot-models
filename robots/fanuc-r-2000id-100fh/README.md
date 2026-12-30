# Fanuc R-2000iD/100FH 3D model

**Model shown:** R-2000iD/100FH  
Interactive 3D, specs and sources: [Fanuc R-2000iD/100FH on Global Robot Index](https://globalrobotindex.com/en/robots/fanuc-r-2000id-100fh#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fanuc-r-2000id-100fh) · [all Fanuc robots](https://globalrobotindex.com/en/companies/fanuc) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | FANUC (fanuc_description) |
| Published as | the manufacturer's own model files |
| Repository | [FANUC-CORPORATION/fanuc_description](https://github.com/FANUC-CORPORATION/fanuc_description) at commit [`fb40c9803a82`](https://github.com/FANUC-CORPORATION/fanuc_description/tree/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2) |
| File | [`fanuc_r2000_description/robot/r2000id_100fh.urdf.xacro`](https://github.com/FANUC-CORPORATION/fanuc_description/blob/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2/fanuc_r2000_description/robot/r2000id_100fh.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The cable loop at the lower pivot is shortened and connector details are simplified.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/fanuc-r-2000id-100fh--d2d6b6e9b2b8.glb) (version `d2d6b6e9b2b8`), or rebuild it with `python -m gri_models.build =fanuc-r-2000id-100fh`.
- Size: 2.13 m tall, 80497 triangles, 405 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fanuc-r-2000id-100fh/`](../../review/fanuc-r-2000id-100fh/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
