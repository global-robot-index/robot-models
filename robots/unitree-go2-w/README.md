# Unitree Robotics Go2-W 3D model

**Model shown:** Go2-W (standing pose)  
Interactive 3D, specs and sources: [Unitree Robotics Go2-W on Global Robot Index](https://globalrobotindex.com/en/robots/unitree-go2-w#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/unitree-go2-w) · [all Unitree Robotics robots](https://globalrobotindex.com/en/companies/unitree-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Unitree Robotics (unitree_mujoco) |
| Published as | the manufacturer's own model files |
| Repository | [unitreerobotics/unitree_mujoco](https://github.com/unitreerobotics/unitree_mujoco) at commit [`1eb6642e3f3f`](https://github.com/unitreerobotics/unitree_mujoco/tree/1eb6642e3f3fdfb7fb13a9794fd6a2dd93ea0e7d) |
| File | [`unitree_robots/go2w/go2w.xml`](https://github.com/unitreerobotics/unitree_mujoco/blob/1eb6642e3f3fdfb7fb13a9794fd6a2dd93ea0e7d/unitree_robots/go2w/go2w.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (body, leg) for the 3D viewer; 16 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/unitree-go2-w--83acc20a53c8.glb) (version `83acc20a53c8`), or rebuild it with `python -m gri_models.build =unitree-go2-w`.
- Size: 0.448 m tall, 220000 triangles, 1103 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/unitree-go2-w/`](../../review/unitree-go2-w/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
