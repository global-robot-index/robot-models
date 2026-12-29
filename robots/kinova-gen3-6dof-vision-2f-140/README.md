# Kinova Gen3 3D model, configurator version

**Model shown:** Gen3 6-DoF with the vision module, Robotiq 2F-140 gripper (Kinova model file gen3.xacro)  
An add-on version shown in the official configurator on [Kinova Gen3 on Global Robot Index](https://globalrobotindex.com/en/robots/kinova-gen3#configure) for: edition gen3-6dof, robotiq-2f-140, vision-module.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kinova-gen3) · [all Kinova robots](https://globalrobotindex.com/en/companies/kinova) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Kinova (ros2_kortex) |
| Published as | the manufacturer's own model files |
| Repository | [Kinovarobotics/ros2_kortex](https://github.com/Kinovarobotics/ros2_kortex) at commit [`ca433b079d67`](https://github.com/Kinovarobotics/ros2_kortex/tree/ca433b079d672100cb1d42ee27049da548c08e2c) |
| File | [`kortex_description/robots/gen3.xacro`](https://github.com/Kinovarobotics/ros2_kortex/blob/ca433b079d672100cb1d42ee27049da548c08e2c/kortex_description/robots/gen3.xacro) (Xacro) |
| Also uses | `robotiq_description` from [robotiq/robotiq-ros](https://github.com/robotiq/robotiq-ros/tree/2aa9724d6f74a24595ae1eadd9eae0176d447966/grippers/robotiq_description) at `2aa9724d6f74` (BSD-3-Clause) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, arm, wrist, flange, gripper) for the 3D viewer; 12 documented joints kept.
- Xacro package robotiq_description taken from https://github.com/robotiq/robotiq-ros at 2aa9724d6f74
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kinova-gen3-6dof-vision-2f-140--bb90ab7b1699.glb) (version `bb90ab7b1699`), or rebuild it with `python -m gri_models.build =kinova-gen3-6dof-vision-2f-140`.
- Size: 0.727 m tall, 163628 triangles, 834 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kinova-gen3-6dof-vision-2f-140/`](../../review/kinova-gen3-6dof-vision-2f-140/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
