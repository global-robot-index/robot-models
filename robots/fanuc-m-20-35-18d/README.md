# Fanuc M-20/35-18D 3D model

**Model shown:** M-20/35-18D  
Interactive 3D, specs and sources: [Fanuc M-20/35-18D on Global Robot Index](https://globalrobotindex.com/en/robots/fanuc-m-20-35-18d#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fanuc-m-20-35-18d) · [all Fanuc robots](https://globalrobotindex.com/en/companies/fanuc) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | FANUC (fanuc_description) |
| Published as | the manufacturer's own model files |
| Repository | [FANUC-CORPORATION/fanuc_description](https://github.com/FANUC-CORPORATION/fanuc_description) at commit [`fb40c9803a82`](https://github.com/FANUC-CORPORATION/fanuc_description/tree/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2) |
| File | [`fanuc_m20_description/robot/m20_35_18d.urdf.xacro`](https://github.com/FANUC-CORPORATION/fanuc_description/blob/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2/fanuc_m20_description/robot/m20_35_18d.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** FANUC’s engineering model shows the black and red drive housings without the yellow lower-joint cover seen in the product photo.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/fanuc-m-20-35-18d--a0f8ba1db044.glb) (version `a0f8ba1db044`), or rebuild it with `python -m gri_models.build =fanuc-m-20-35-18d`.
- Size: 1.598 m tall, 125363 triangles, 649 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fanuc-m-20-35-18d/`](../../review/fanuc-m-20-35-18d/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
