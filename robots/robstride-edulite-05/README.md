# Robstride EduLite 05 3D model

**Model shown:** EduLite 05 — supplier-simplified static exterior; hardware revision unmarked  
Interactive 3D, specs and sources: [Robstride EduLite 05 on Global Robot Index](https://globalrobotindex.com/en/robots/robstride-edulite-05#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robstride-edulite-05) · [all Robstride robots](https://globalrobotindex.com/en/companies/robstride) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RobStride (STEP geometry); Global Robot Index (intact EL05_L5 tessellation and URDF preparation) |
| Published as | gri |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`fe3abd67dae2`](https://github.com/global-robot-index/robot-models/tree/fe3abd67dae27850a0cef7e8a52e09bbea55ef3c) |
| File | [`review/robstride-edulite-05/sources/prepared/el05.urdf`](https://github.com/global-robot-index/robot-models/blob/fe3abd67dae27850a0cef7e8a52e09bbea55ef3c/review/robstride-edulite-05/sources/prepared/el05.urdf) (URDF) |
| Licence | MIT AND Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (actuator) for the 3D viewer; 0 documented joints kept.
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Supplier-simplified static actuator exterior; hardware revision unmarked. Detailed fasteners and internal parts may differ. No shaft motion, exploded view or internals. Uniform grey; no source colours, labels or textures. Vertex alignment is not exact surface equivalence. Preparation retains four zero-area triangles; web export has four fewer triangles after standard processing.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robstride-edulite-05--1508caa23c80.glb) (version `1508caa23c80`), or rebuild it with `python -m gri_models.build =robstride-edulite-05`.
- Size: 0.047 m tall, 205508 triangles, 951 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robstride-edulite-05/`](../../review/robstride-edulite-05/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
