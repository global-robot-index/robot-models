# RealMan Robotics RM75 Standard 3D model

**Model shown:** RM75 Standard — 7 axes, 5 kg payload, 610 mm reach; no 6F/6FB sensor  
Interactive 3D, specs and sources: [RealMan Robotics RM75 Standard on Global Robot Index](https://globalrobotindex.com/en/robots/rm75#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/rm75) · [all RealMan Robotics robots](https://globalrobotindex.com/en/companies/realman-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RealMan Robotics |
| Published as | the manufacturer's own model files |
| Repository | [RealManRobot/rm_robot](https://github.com/RealManRobot/rm_robot) at commit [`62869d45c2c6`](https://github.com/RealManRobot/rm_robot/tree/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f) |
| File | [`rm_description/urdf/RM75/rm_75.urdf`](https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/rm_description/urdf/RM75/rm_75.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the RM75 Standard arm only. Excludes 6F/6FB force-sensor versions, vision variants, end tools, external controller and installation geometry. The flange group is the original terminal tool-interface mesh. Maker transforms and joint limits are unmodified inputs, including rounded rotations. The manifest rounds joint limits to four decimal places in radians. Displayed dimensions describe the zero pose, not the 610 mm working radius. Root LICENSE/README grant Apache-2.0; package.xml inconsistently says BSD and retains TODO author/maintainer fields.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/rm75--4069479cd8df.glb) (version `4069479cd8df`), or rebuild it with `python -m gri_models.build =rm75`.
- Size: 0.851 m tall, 56191 triangles, 338 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/rm75/`](../../review/rm75/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
