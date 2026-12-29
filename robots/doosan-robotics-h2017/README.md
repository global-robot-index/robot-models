# Doosan Robotics H2017 3D model

**Model shown:** H2017  
Interactive 3D, specs and sources: [Doosan Robotics H2017 on Global Robot Index](https://globalrobotindex.com/en/robots/doosan-robotics-h2017#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/doosan-robotics-h2017) · [all Doosan Robotics robots](https://globalrobotindex.com/en/companies/doosan-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Doosan Robotics (doosan-robot2) |
| Published as | the manufacturer's own model files |
| Repository | [DoosanRobotics/doosan-robot2](https://github.com/DoosanRobotics/doosan-robot2) at commit [`243af5d1a071`](https://github.com/DoosanRobotics/doosan-robot2/tree/243af5d1a071f030818bbcd6e9e5ee23d9edacae) |
| File | [`dsr_description2/urdf/h2017.urdf`](https://github.com/DoosanRobotics/doosan-robot2/blob/243af5d1a071f030818bbcd6e9e5ee23d9edacae/dsr_description2/urdf/h2017.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Repaired mesh H2017_2_2.dae: leading whitespace before XML declaration
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/doosan-robotics-h2017--89161f83142b.glb) (version `89161f83142b`), or rebuild it with `python -m gri_models.build =doosan-robotics-h2017`.
- Size: 2.044 m tall, 89394 triangles, 453 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/doosan-robotics-h2017/`](../../review/doosan-robotics-h2017/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
