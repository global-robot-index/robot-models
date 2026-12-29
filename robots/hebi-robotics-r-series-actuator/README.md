# HEBI Robotics R-Series Actuator 3D model

**Model shown:** HEBI R-Series — R8 straight-connector exterior; gear ratio unspecified  
Interactive 3D, specs and sources: [HEBI Robotics R-Series Actuator on Global Robot Index](https://globalrobotindex.com/en/robots/hebi-robotics-r-series-actuator#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hebi-robotics-r-series-actuator) · [all HEBI Robotics robots](https://globalrobotindex.com/en/companies/hebi-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | HEBI Robotics (complete R8 mesh); Global Robot Index (static URDF preparation) |
| Published as | gri |
| Repository | [global-robot-index/robot-models](https://github.com/global-robot-index/robot-models) at commit [`2a433147fc51`](https://github.com/global-robot-index/robot-models/tree/2a433147fc51381a84e9de72e9f90715daa38f34) |
| File | [`review/hebi-robotics-r-series-actuator/sources/prepared/r8.urdf`](https://github.com/global-robot-index/robot-models/blob/2a433147fc51381a84e9de72e9f90715daa38f34/review/hebi-robotics-r-series-actuator/sources/prepared/r8.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (actuator) for the 3D viewer; 0 documented joints kept.
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** R8 straight-connector member of the R-Series family only; gear ratio unspecified. Other sizes such as R25 and right-angle connector configurations are not shown. Simplified static supplier exterior: output/rear mounting-hole details and fasteners are simplified or omitted. Uniform source black does not reproduce the translucent cover, finishes or labels; threads and connector details differ. No internal electronics, cables, shaft motion or exploded view. Not manufacturing-fit geometry.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hebi-robotics-r-series-actuator--37d8ee140e2f.glb) (version `37d8ee140e2f`), or rebuild it with `python -m gri_models.build =hebi-robotics-r-series-actuator`.
- Size: 0.051 m tall, 35912 triangles, 184 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hebi-robotics-r-series-actuator/`](../../review/hebi-robotics-r-series-actuator/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
