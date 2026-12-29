# RobStride 00 3D model

**Model shown:** RobStride 00 — supplier-simplified static exterior; hardware revision unmarked  
Interactive 3D, specs and sources: [RobStride 00 on Global Robot Index](https://globalrobotindex.com/en/robots/robstride-00#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robstride-00) · [all Robstride robots](https://globalrobotindex.com/en/companies/robstride) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RobStride (STEP geometry); Global Robot Index (intact RS00-L1 tessellation and URDF preparation) |
| Published as | gri |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`4841d492771d`](https://github.com/global-robot-index/robot-models/tree/4841d492771d551ad721ea1221779d37445d0dc1) |
| File | [`review/robstride-00/sources/prepared/rs00.urdf`](https://github.com/global-robot-index/robot-models/blob/4841d492771d551ad721ea1221779d37445d0dc1/review/robstride-00/sources/prepared/rs00.urdf) (URDF) |
| Licence | MIT AND Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (actuator) for the 3D viewer; 0 documented joints kept.
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Supplier-simplified static exterior; hardware/protocol revision unmarked. Shallow connector recesses omit sockets/contacts; fasteners, threads, hole depths and internals are simplified. Not manufacturing-fit geometry or exact surface equivalence. Uniform grey; no source colours, labels or textures. No shaft motion, exploded view or internals. Preparation retains32 zero-area triangles; standard web compression may remove degenerates.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robstride-00--3f669a69a79d.glb) (version `3f669a69a79d`), or rebuild it with `python -m gri_models.build =robstride-00`.
- Size: 0.052 m tall, 179278 triangles, 845 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robstride-00/`](../../review/robstride-00/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
