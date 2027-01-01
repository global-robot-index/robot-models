# Elephant Robotics myAGV Pro 3D model

**Model shown:** myAGV Pro – Mecanum wheels and top LiDAR  
Interactive 3D, specs and sources: [Elephant Robotics myAGV Pro on Global Robot Index](https://globalrobotindex.com/en/robots/elephant-myagv-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/elephant-myagv-pro) · [all Elephant Robotics robots](https://globalrobotindex.com/en/companies/elephant-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Elephant Robotics |
| Published as | the manufacturer's own model files |
| Repository | [elephantrobotics/agv_pro_ros2](https://github.com/elephantrobotics/agv_pro_ros2) at commit [`ac17d2253e6d`](https://github.com/elephantrobotics/agv_pro_ros2/tree/ac17d2253e6d734e5c4e3ea077e58310b5d83792) |
| File | [`agv_pro_description/urdf/agv_pro.urdf`](https://github.com/elephantrobotics/agv_pro_ros2/blob/ac17d2253e6d734e5c4e3ea077e58310b5d83792/agv_pro_description/urdf/agv_pro.urdf) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 3 component groups (base, wheel, sensor) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.54, 0.56, 0.59, 1]
- Colours: one main colour per part as shown in the maker's photo for right_rear_wheel_link, right_front_wheel_link, left_front_wheel_link, left_rear_wheel_link, laser_link
- Motion: 4 joints are excluded from animation by the package motion filter, which animates only the joints it matches (right_rear_wheel_joint, right_front_wheel_joint, left_front_wheel_joint, left_rear_wheel_joint)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Elephant Robotics’ static simulation with Mecanum wheels and a round LiDAR. The rails are about 244 mm high; the sensor raises the total to 258 mm. Camera and charging options vary. No arm or separate camera module is shown. Colours, lights, controls and ports are simplified. Simulation masses differ from the product.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/elephant-myagv-pro--9567701a7bf7.glb) (version `9567701a7bf7`), or rebuild it with `python -m gri_models.build =elephant-myagv-pro`.
- Size: 0.258 m tall, 220000 triangles, 1115 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/elephant-myagv-pro/`](../../review/elephant-myagv-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
