# Robotnik RB-VOGUI 3D model

**Model shown:** RB-VOGUI — original 530 mm-high base, four-wheel steering, S300 scanners  
Specs, photos and sources: [Robotnik RB-VOGUI on Global Robot Index](https://globalrobotindex.com/en/robots/robotnik-rb-vogui).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotnik-rb-vogui) · [all Robotnik robots](https://globalrobotindex.com/en/companies/robotnik-automation) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Robotnik Automation S.L. |
| Published as | the manufacturer's own model files |
| Repository | [RobotnikAutomation/robotnik_description](https://github.com/RobotnikAutomation/robotnik_description) at commit [`48b4d3cbe9c9`](https://github.com/RobotnikAutomation/robotnik_description/tree/48b4d3cbe9c9db56cca7b6b1976890547c431d95) |
| File | [`robots/rbvogui/rbvogui.urdf.xacro`](https://github.com/RobotnikAutomation/robotnik_description/blob/48b4d3cbe9c9db56cca7b6b1976890547c431d95/robots/rbvogui/rbvogui.urdf.xacro) (Xacro) |
| Also uses | `robotnik_sensors` from [RobotnikAutomation/robotnik_sensors](https://github.com/RobotnikAutomation/robotnik_sensors/tree/0b86070f82b588cae5dd3abfe36fb6e478b7807e/robotnik_sensors) at `0b86070f82b5` (BSD-3-Clause) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (body, wheel, sensor) for the 3D viewer; 8 documented joints kept.
- Xacro package robotnik_sensors taken from https://github.com/RobotnikAutomation/robotnik_sensors at 0b86070f82b5
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the maker’s pinned RB-VOGUI simulation assembly, not RB-VOGUI+ or XL. Published datasheets differ across revisions; the source does not establish a serial-number range. Source image textures are reduced to average mesh colours during conversion; printed markings and texture-only camera or scanner surface details are not reproduced. Shows the original 530 mm-high base configuration documented in Robotnik’s 2021 datasheet. The S300 scanners extend the model’s overall footprint beyond the nominal chassis dimensions. It does not represent the taller Outdoor Scan configuration in the July 2024 datasheet.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =robotnik-rb-vogui`.
- Size: 0.53 m tall, 220000 triangles, 1180 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotnik-rb-vogui/`](../../review/robotnik-rb-vogui/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
