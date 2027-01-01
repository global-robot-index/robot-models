# PAL Robotics TIAGo Pro 3D model

**Model shown:** TIAGo Pro – dual arms with PAL Pro grippers, omnidirectional base  
Interactive 3D, specs and sources: [PAL Robotics TIAGo Pro on Global Robot Index](https://globalrobotindex.com/en/robots/pal-robotics-tiago-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pal-robotics-tiago-pro) · [all PAL Robotics robots](https://globalrobotindex.com/en/companies/pal-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | PAL Robotics |
| Published as | the manufacturer's own model files |
| Repository | [pal-robotics/tiago_pro_robot](https://github.com/pal-robotics/tiago_pro_robot) at commit [`9a1fb8e48e7d`](https://github.com/pal-robotics/tiago_pro_robot/tree/9a1fb8e48e7da22fe932c2dc1f8fc2528571c094) |
| File | [`tiago_pro_description/robots/tiago_pro.urdf.xacro`](https://github.com/pal-robotics/tiago_pro_robot/blob/9a1fb8e48e7da22fe932c2dc1f8fc2528571c094/tiago_pro_description/robots/tiago_pro.urdf.xacro) (Xacro) |
| Also uses | `pal_urdf_utils` from [pal-robotics/pal_urdf_utils](https://github.com/pal-robotics/pal_urdf_utils/tree/f5871001173e140b48d7a41debf04cc76babf1d2/.) at `f5871001173e` (Apache-2.0) |
| Also uses | `pal_sea_arm_description` from [pal-robotics/pal_sea_arm](https://github.com/pal-robotics/pal_sea_arm/tree/47558dd9cb16b7783a83b8d57acbefb4811facbd/pal_sea_arm_description) at `47558dd9cb16` (Apache-2.0) |
| Also uses | `tiago_pro_head_description` from [pal-robotics/tiago_pro_head_robot](https://github.com/pal-robotics/tiago_pro_head_robot/tree/fe6c976eb7a5ece1b449ca2afb268f9bfcb48e11/tiago_pro_head_description) at `fe6c976eb7a5` (Apache-2.0) |
| Also uses | `omni_base_description` from [pal-robotics/omni_base_robot](https://github.com/pal-robotics/omni_base_robot/tree/b52da1405031e39b99c2df6fb5f68c7b6b33a6ed/omni_base_description) at `b52da1405031` (Apache-2.0) |
| Also uses | `pal_pro_gripper_description` from [pal-robotics/pal_pro_gripper](https://github.com/pal-robotics/pal_pro_gripper/tree/5c27e306a582090e45238fe22e7a479b0daade77/pal_pro_gripper_description) at `5c27e306a582` (Apache-2.0) |
| Also uses | `realsense2_description` from [realsenseai/realsense-ros](https://github.com/realsenseai/realsense-ros/tree/960306819f45006ca3f903aa046bed32c509679a/realsense2_description) at `960306819f45` (Apache-2.0) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 7 component groups (sensor, base, wheel, torso, head, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Colour palette omitted before Xacro expansion: $(find pal_urdf_utils)/urdf/materials.urdf.xacro; display colours supplied separately
- Xacro package pal_urdf_utils taken from https://github.com/pal-robotics/pal_urdf_utils at f5871001173e
- Xacro package pal_sea_arm_description taken from https://github.com/pal-robotics/pal_sea_arm at 47558dd9cb16
- Xacro package tiago_pro_head_description taken from https://github.com/pal-robotics/tiago_pro_head_robot at fe6c976eb7a5
- Xacro package omni_base_description taken from https://github.com/pal-robotics/omni_base_robot at b52da1405031
- Xacro package pal_pro_gripper_description taken from https://github.com/pal-robotics/pal_pro_gripper at 5c27e306a582
- Xacro package realsense2_description taken from https://github.com/realsenseai/realsense-ros at 960306819f45
- Colours: source colours replaced by one neutral finish [0.74, 0.76, 0.77, 1]
- Colours: one main colour per part as shown in the maker's photo for head_front_camera_color_eye_frame, base_rear_laser_link, base_front_laser_link, suspension_front_right_link, wheel_front_right_link, suspension_front_left_link, wheel_front_left_link, suspension_rear_right_link, wheel_rear_right_link, suspension_rear_left_link, wheel_rear_left_link, torso_fixed_column_link, head_screen_link, head_front_camera_bottom_screw_frame, head_front_camera_link, arm_left_1_link, arm_left_2_link, arm_left_3_link, arm_left_4_link, arm_left_5_link, arm_left_6_link, arm_left_7_link, arm_left_tool_link, gripper_left_base_link, gripper_left_grasping_link, gripper_left_screw_left_link, gripper_left_base_finger_left_link, gripper_left_inner_finger_left_link, gripper_left_outer_finger_left_link, gripper_left_fingertip_left_link, gripper_left_screw_right_link, gripper_left_base_finger_right_link, gripper_left_inner_finger_right_link, gripper_left_outer_finger_right_link, gripper_left_fingertip_right_link, arm_right_1_link, arm_right_2_link, arm_right_3_link, arm_right_4_link, arm_right_5_link, arm_right_6_link, arm_right_7_link, arm_right_tool_link, gripper_right_base_link, gripper_right_grasping_link, gripper_right_screw_left_link, gripper_right_base_finger_left_link, gripper_right_inner_finger_left_link, gripper_right_outer_finger_left_link, gripper_right_fingertip_left_link, gripper_right_screw_right_link, gripper_right_base_finger_right_link, gripper_right_inner_finger_right_link, gripper_right_outer_finger_right_link, gripper_right_fingertip_right_link
- Motion: 37 joints are excluded from animation by the package motion filter, which animates only the joints it matches (wheel_front_right_joint, wheel_front_left_joint, wheel_rear_right_joint, wheel_rear_left_joint, torso_lift_joint, head_1_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static PAL ROS model in illustrative greys, torso raised 195 mm and arms bent. The rear tray is included. The screen is blank. The D435 camera, scanners, chest and shoulder covers, lift bellows, gripper mounts, ports, rollers and fasteners are simplified. The model’s inertial values differ from the product’s weight. This view does not indicate working reach, clearance, payload or sensing performance.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/pal-robotics-tiago-pro--28381a3d5096.glb) (version `28381a3d5096`), or rebuild it with `python -m gri_models.build =pal-robotics-tiago-pro`.
- Size: 1.39 m tall, 220000 triangles, 1210 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pal-robotics-tiago-pro/`](../../review/pal-robotics-tiago-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
