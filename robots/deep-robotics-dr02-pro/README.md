# Deep Robotics DR02 3D model, configurator version

**Model shown:** DR02 Pro (Deep Robotics model file DR02_pro: 7-DoF arms, 3-DoF waist, 2-DoF head)  
An add-on version shown in the official configurator on [Deep Robotics DR02 on Global Robot Index](https://globalrobotindex.com/en/robots/deep-robotics-dr02#configure) for: edition dr02-pro.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/deep-robotics-dr02) · [all Deep Robotics robots](https://globalrobotindex.com/en/companies/deep-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Deep Robotics (deep_robotics_model) |
| Published as | the manufacturer's own model files |
| Repository | [DeepRoboticsLab/deep_robotics_model](https://github.com/DeepRoboticsLab/deep_robotics_model) at commit [`d1a3900e7faf`](https://github.com/DeepRoboticsLab/deep_robotics_model/tree/d1a3900e7faf7eda9e28f20715b42e871dbfd295) |
| File | [`DR02/mjcf/pro/DR02_pro.xml`](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/d1a3900e7faf7eda9e28f20715b42e871dbfd295/DR02/mjcf/pro/DR02_pro.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, arm, hand, head, leg, foot) for the 3D viewer; 31 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The hands in Deep Robotics' DR02 Pro model are rigid shapes without finger joints; the end effector delivered (a gripper or a dexterous hand) depends on the order.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/deep-robotics-dr02-pro--2b60c47d26c7.glb) (version `2b60c47d26c7`), or rebuild it with `python -m gri_models.build =deep-robotics-dr02-pro`.
- Size: 1.792 m tall, 220000 triangles, 1134 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/deep-robotics-dr02-pro/`](../../review/deep-robotics-dr02-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
