# DJI RoboMaster S1 3D model

**Model shown:** RoboMaster S1 — community 2021 description, default exterior configuration  
Specs, photos and sources: [DJI RoboMaster S1 on Global Robot Index](https://globalrobotindex.com/en/robots/dji-robomaster-s1).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dji-robomaster-s1) · [all DJI robots](https://globalrobotindex.com/en/companies/dji) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Jérôme Guzzi / jeguzzi/robomaster_ros |
| Published as | a community model |
| Repository | [jeguzzi/robomaster_ros](https://github.com/jeguzzi/robomaster_ros) at commit [`a8cdf42b5a71`](https://github.com/jeguzzi/robomaster_ros/tree/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3) |
| File | [`robomaster_description/urdf/robomaster_s1.urdf.xacro`](https://github.com/jeguzzi/robomaster_ros/blob/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3/robomaster_description/urdf/robomaster_s1.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (body, sensor, wheel) for the 3D viewer; 0 documented joints kept.
- Motion: 6 joints are excluded from animation by the package motion filter, which animates only the joints it matches (front_left_wheel_joint, front_right_wheel_joint, rear_left_wheel_joint, rear_right_wheel_joint, blaster_joint, gimbal_joint)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the community description of RoboMaster S1: four Mecanum wheels, gimbal/blaster, gimbal-mounted camera and intelligent controller. Default source pose, no optional ToF sensors, no reconstructed internals. Part groups identify physical source components, not verified service assemblies. The source has four wheel joints and two gimbal joints. Its pitch limits (-0.5236 to 0.4363 rad) are not reconciled to DJI controllable pitch -20 to +35 degrees, so full joint behaviour is unvalidated. Joint animation is disabled; this is not a claim of zero physical DoF. Exploded view is disabled; components remain assembled. Third-party community geometry under the repository root MIT grant, pending asset-rights review. The package licence field is TODO; Blender metadata does not prove original authorship. DJI product references identify the hardware, not approval of this model. Source material appearance may be simplified during conversion. DJI S1 specifications give 320 x 240 x 270 mm (length x width x height). Independent PyCollada reproduces unscaled source bounds 333.770426 x 245.068141 x 342.222640 mm. Upright antennas determine maximum height, but housing without antennas still reaches 277.373 mm, above DJI 270 mm; antennas do not explain the entire discrepancy. Source transforms are correct. Qualified independent identity review remains required; no rescaling or exact dimensional approval.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =dji-robomaster-s1`.
- Size: 0.342 m tall, 49519 triangles, 283 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dji-robomaster-s1/`](../../review/dji-robomaster-s1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
