# DJI RoboMaster EP Core 3D model

**Model shown:** RoboMaster EP Core — community 2021 description, default exterior configuration  
Specs, photos and sources: [DJI RoboMaster EP Core on Global Robot Index](https://globalrobotindex.com/en/robots/dji-robomaster-ep-core).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dji-robomaster-ep-core) · [all DJI robots](https://globalrobotindex.com/en/companies/dji) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Jérôme Guzzi / jeguzzi/robomaster_ros |
| Published as | a community model |
| Repository | [jeguzzi/robomaster_ros](https://github.com/jeguzzi/robomaster_ros) at commit [`a8cdf42b5a71`](https://github.com/jeguzzi/robomaster_ros/tree/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3) |
| File | [`robomaster_description/urdf/robomaster_ep.urdf.xacro`](https://github.com/jeguzzi/robomaster_ros/blob/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3/robomaster_description/urdf/robomaster_ep.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (body, sensor, wheel, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Motion: 25 joints are excluded from animation by the package motion filter, which animates only the joints it matches (front_left_wheel_joint, front_right_wheel_joint, rear_left_wheel_joint, rear_right_wheel_joint, arm_1_joint, arm_2_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the community description of RoboMaster EP Core: four Mecanum wheels, parallel arm, gripper, metal extension and arm-mounted camera. Default source pose, no optional ToF sensors, no reconstructed internals. Part groups identify physical source components, not verified service assemblies. The arm has partial mimic relationships, while gripper linkage joints are independent continuous joints without complete coupling. Coupled mechanics and physical end stops are not verified. Joint animation is disabled; this is not a claim of zero physical DoF. Exploded view is disabled; components remain assembled. Third-party community geometry under the repository root MIT grant, pending asset-rights review. The package licence field is TODO; Blender metadata does not prove original authorship. DJI product references identify the hardware, not approval of this model. Source material appearance may be simplified during conversion. DJI EP Core manual/FAQ gives 390 x 245 x 330 mm and about 3.3 kg; its indexed support spec table also gives a conflicting 320 x 240 x 270 mm. The manual value is the identity reference, not a rescaling target. Independent PyCollada reproduces unscaled source bounds 409.263974 x 245.068141 x 340.153908 mm: camera determines height, gripper finger the front extent. Source transforms are correct; DJI measuring pose is undefined. Original manual page 6 supplies the exact product configuration diagram, but not dimensional equivalence approval. Live listing has no accepted photo; qualified independent review remains required.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =dji-robomaster-ep-core`.
- Size: 0.34 m tall, 61667 triangles, 348 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dji-robomaster-ep-core/`](../../review/dji-robomaster-ep-core/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
