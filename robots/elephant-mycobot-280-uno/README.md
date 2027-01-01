# Elephant Robotics myCobot 280 UNO 3D model

**Model shown:** myCobot 280 UNO R4 – Arduino ROS 2 model on its mounting plate  
Interactive 3D, specs and sources: [Elephant Robotics myCobot 280 UNO on Global Robot Index](https://globalrobotindex.com/en/robots/elephant-mycobot-280-uno#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/elephant-mycobot-280-uno) · [all Elephant Robotics robots](https://globalrobotindex.com/en/companies/elephant-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Elephant Robotics |
| Published as | the manufacturer's own model files |
| Repository | [elephantrobotics/mycobot_ros2](https://github.com/elephantrobotics/mycobot_ros2) at commit [`03e6f94e522c`](https://github.com/elephantrobotics/mycobot_ros2/tree/03e6f94e522c84ee8a07e8c08c0860b976169717) |
| File | [`mycobot_description/urdf/mycobot_280_arduino/mycobot_280_arduino.urdf`](https://github.com/elephantrobotics/mycobot_ros2/blob/03e6f94e522c84ee8a07e8c08c0860b976169717/mycobot_description/urdf/mycobot_280_arduino/mycobot_280_arduino.urdf) (URDF) |
| Licence | BSD-2-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 4 component groups (base, shoulder, arm, wrist) for the 3D viewer; 0 documented joints kept.
- COLLADA units: G_base.dae, 0.001 metres per file unit
- COLLADA units: joint1.dae, 0.001 metres per file unit
- Colours: source colours replaced by one neutral finish [0.77, 0.8, 0.82, 1]
- Motion: 6 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint2_to_joint1, joint3_to_joint2, joint4_to_joint3, joint5_to_joint4, joint6_to_joint5, joint6output_to_joint6)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** UNO R4 on the mounting plate from Elephant Robotics’ Arduino simulation, not the UNO Q. The controller cover is closed, the panel and wrist display are blank, and small fittings are simplified. External cables and separate accessories are not shown. The static view does not represent joint limits or the working envelope.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/elephant-mycobot-280-uno--0447a1e10e05.glb) (version `0447a1e10e05`), or rebuild it with `python -m gri_models.build =elephant-mycobot-280-uno`.
- Size: 0.462 m tall, 188814 triangles, 958 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/elephant-mycobot-280-uno/`](../../review/elephant-mycobot-280-uno/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
