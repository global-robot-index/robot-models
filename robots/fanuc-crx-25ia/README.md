# Fanuc CRX-25iA 3D model

**Model shown:** CRX-25iA (official shared CRX-30iA description)  
Interactive 3D, specs and sources: [Fanuc CRX-25iA on Global Robot Index](https://globalrobotindex.com/en/robots/fanuc-crx-25ia#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fanuc-crx-25ia) · [all Fanuc robots](https://globalrobotindex.com/en/companies/fanuc) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | FANUC (fanuc_description) |
| Published as | the manufacturer's own model files |
| Repository | [FANUC-CORPORATION/fanuc_description](https://github.com/FANUC-CORPORATION/fanuc_description) at commit [`fb40c9803a82`](https://github.com/FANUC-CORPORATION/fanuc_description/tree/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2) |
| File | [`fanuc_crx_description/robot/crx30ia.urdf.xacro`](https://github.com/FANUC-CORPORATION/fanuc_description/blob/fb40c9803a826ba68c7c8e28ba904a25efa7fcd2/fanuc_crx_description/robot/crx30ia.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** FANUC designates its CRX-30iA model files as the official description for CRX-25iA. This viewer uses that shared description; it does not assign a 30 kg payload rating to this listing. The six joints use FANUC's shared description and its published model limits. This is a geometry viewer, not a validated controller or a guarantee of every CRX-25iA production revision's appearance or operating limits. No gripper, controller or pedestal is shown.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/fanuc-crx-25ia--ce4b244307ec.glb) (version `ce4b244307ec`), or rebuild it with `python -m gri_models.build =fanuc-crx-25ia`.
- Size: 1.42 m tall, 91578 triangles, 447 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fanuc-crx-25ia/`](../../review/fanuc-crx-25ia/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
