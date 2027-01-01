# MiR250 3D model

**Model shown:** MiR250 – DFKI community model  
Interactive 3D, specs and sources: [MiR250 on Global Robot Index](https://globalrobotindex.com/en/robots/mir-mobile-industrial-robots-mir250#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/mir-mobile-industrial-robots-mir250) · [all MiR robots](https://globalrobotindex.com/en/companies/mir) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Martin Günther (DFKI GmbH) and contributors |
| Published as | a community model |
| Repository | [DFKI-NI/mir_robot](https://github.com/DFKI-NI/mir_robot) at commit [`0f3278539201`](https://github.com/DFKI-NI/mir_robot/tree/0f32785392019e19dc8919e573f63ab3c85b5c0c) |
| File | [`mir_description/urdf/mir.urdf.xacro`](https://github.com/DFKI-NI/mir_robot/blob/0f32785392019e19dc8919e573f63ab3c85b5c0c/mir_description/urdf/mir.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, sensor, wheel) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.48, 0.49, 0.52, 1]
- Motion: 10 joints are excluded from animation by the package motion filter, which animates only the joints it matches (left_wheel_joint, right_wheel_joint, fl_caster_rotation_joint, fl_caster_wheel_joint, fr_caster_rotation_joint, fr_caster_wheel_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static community model of the unloaded MiR250, without a top module. Corner scanners are approximate and project slightly above the deck. The model is about 307 mm high versus 300 mm specified. Wheels, caster brackets, lights, buttons, connectors and panel details are simplified and shown in grey. Its simulation mass differs from the robot’s published weight. This is not a navigation, clearance or load-planning model.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/mir-mobile-industrial-robots-mir250--57d454a37f4f.glb) (version `57d454a37f4f`), or rebuild it with `python -m gri_models.build =mir-mobile-industrial-robots-mir250`.
- Size: 0.307 m tall, 113694 triangles, 518 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/mir-mobile-industrial-robots-mir250/`](../../review/mir-mobile-industrial-robots-mir250/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
