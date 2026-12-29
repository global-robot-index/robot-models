# Universal Robots UR16e 3D model

**Model shown:** UR16e  
Interactive 3D, specs and sources: [Universal Robots UR16e on Global Robot Index](https://globalrobotindex.com/en/robots/universal-robots-ur16e#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/universal-robots-ur16e) · [all Universal Robots robots](https://globalrobotindex.com/en/companies/universal-robots) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Universal Robots (ROS2 description) |
| Published as | the manufacturer's own model files |
| Repository | [UniversalRobots/Universal_Robots_ROS2_Description](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description) at commit [`22f055da2fa7`](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/tree/22f055da2fa7e2158254426107d1f257fd56aebb) |
| File | [`urdf/ur.urdf.xacro`](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description/blob/22f055da2fa7e2158254426107d1f257fd56aebb/urdf/ur.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/universal-robots-ur16e--38bcece3a71d.glb) (version `38bcece3a71d`), or rebuild it with `python -m gri_models.build =universal-robots-ur16e`.
- Size: 0.719 m tall, 129620 triangles, 648 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/universal-robots-ur16e/`](../../review/universal-robots-ur16e/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
