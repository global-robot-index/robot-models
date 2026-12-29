# Hesai XT32 3D model

**Model shown:** XT32 — static exterior; hardware revision unmarked in source  
Interactive 3D, specs and sources: [Hesai XT32 on Global Robot Index](https://globalrobotindex.com/en/robots/hesai-xt32#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hesai-xt32) · [all Hesai robots](https://globalrobotindex.com/en/companies/hesai) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Clearpath Robotics (XT32 sensor-description geometry) |
| Published as | a research lab model |
| Repository | [clearpathrobotics/clearpath_common](https://github.com/clearpathrobotics/clearpath_common) at commit [`b3b2bfe9a8b1`](https://github.com/clearpathrobotics/clearpath_common/tree/b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee) |
| File | [`clearpath_sensors_description/meshes/hesai_xt32.stl`](https://github.com/clearpathrobotics/clearpath_common/blob/b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee/clearpath_sensors_description/meshes/hesai_xt32.stl) (mesh files) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (sensor) for the 3D viewer; 0 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static XT32 exterior from Clearpath’s sensor description; no articulation or internal components. Hardware revision is not marked in the source. The model omits the trailing cable and uses an untextured, approximate exterior.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hesai-xt32--90e713d9d8f2.glb) (version `90e713d9d8f2`), or rebuild it with `python -m gri_models.build =hesai-xt32`.
- Size: 0.076 m tall, 3516 triangles, 22 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hesai-xt32/`](../../review/hesai-xt32/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
