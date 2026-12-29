# Kinova Gen3 lite 3D model

**Model shown:** Gen3 lite with 2-finger gripper  
Interactive 3D, specs and sources: [Kinova Gen3 lite on Global Robot Index](https://globalrobotindex.com/en/robots/kinova-gen3-lite#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kinova-gen3-lite) · [all Kinova robots](https://globalrobotindex.com/en/companies/kinova) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Kinova (ros2_kortex) |
| Published as | the manufacturer's own model files |
| Repository | [Kinovarobotics/ros2_kortex](https://github.com/Kinovarobotics/ros2_kortex) at commit [`ca433b079d67`](https://github.com/Kinovarobotics/ros2_kortex/tree/ca433b079d672100cb1d42ee27049da548c08e2c) |
| File | [`kortex_description/robots/gen3_lite_gen3_lite_2f.xacro`](https://github.com/Kinovarobotics/ros2_kortex/blob/ca433b079d672100cb1d42ee27049da548c08e2c/kortex_description/robots/gen3_lite_gen3_lite_2f.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, gripper) for the 3D viewer; 10 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kinova-gen3-lite--496f8f16a833.glb) (version `496f8f16a833`), or rebuild it with `python -m gri_models.build =kinova-gen3-lite`.
- Size: 1.022 m tall, 187176 triangles, 921 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kinova-gen3-lite/`](../../review/kinova-gen3-lite/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
