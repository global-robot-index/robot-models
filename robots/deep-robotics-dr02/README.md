# Deep Robotics DR02 3D model

**Model shown:** DR02 standard edition (Deep Robotics model file DR02_std: 21 joints, 4-DoF arms ending in caps)  
Interactive 3D, specs and sources: [Deep Robotics DR02 on Global Robot Index](https://globalrobotindex.com/en/robots/deep-robotics-dr02#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/deep-robotics-dr02) · [all Deep Robotics robots](https://globalrobotindex.com/en/companies/deep-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Deep Robotics (deep_robotics_model) |
| Published as | the manufacturer's own model files |
| Repository | [DeepRoboticsLab/deep_robotics_model](https://github.com/DeepRoboticsLab/deep_robotics_model) at commit [`d1a3900e7faf`](https://github.com/DeepRoboticsLab/deep_robotics_model/tree/d1a3900e7faf7eda9e28f20715b42e871dbfd295) |
| File | [`DR02/mjcf/standard/DR02_std.xml`](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/d1a3900e7faf7eda9e28f20715b42e871dbfd295/DR02/mjcf/standard/DR02_std.xml) (MJCF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (torso, arm, leg, foot) for the 3D viewer; 21 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Deep Robotics' model of the standard DR02 ends the arms in round caps; an end effector fitted to the robot is not part of the model.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/deep-robotics-dr02--41e33220de7f.glb) (version `41e33220de7f`), or rebuild it with `python -m gri_models.build =deep-robotics-dr02`.
- Size: 1.794 m tall, 220000 triangles, 1131 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/deep-robotics-dr02/`](../../review/deep-robotics-dr02/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
