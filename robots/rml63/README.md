# RealMan Robotics RML63 Standard 3D model

**Model shown:** RML63 Standard — 6 axes, 3 kg payload, 900 mm reach; no 6F/6FB sensor  
Interactive 3D, specs and sources: [RealMan Robotics RML63 Standard on Global Robot Index](https://globalrobotindex.com/en/robots/rml63#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/rml63) · [all RealMan Robotics robots](https://globalrobotindex.com/en/companies/realman-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RealMan Robotics |
| Published as | the manufacturer's own model files |
| Repository | [RealManRobot/rm_robot](https://github.com/RealManRobot/rm_robot) at commit [`62869d45c2c6`](https://github.com/RealManRobot/rm_robot/tree/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f) |
| File | [`rm_description/urdf/RML63/rml_63_description.urdf`](https://github.com/RealManRobot/rm_robot/blob/62869d45c2c66b8a0ee6265612ebb812a0f2ad5f/rm_description/urdf/RML63/rml_63_description.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the RML63 Standard standalone arm only, excluding 6F/6FB force sensors, vision variants, end tools, external controller and installation geometry. Source transforms and limits are retained as inputs; manifest limits are rounded to four decimal radians. Dimensions describe the zero pose, not the 900 mm working radius. Kinematics confirm the nominal axial span with lateral offsets; maximum tool workspace has not been independently validated. Root LICENSE/README grant Apache-2.0; package.xml inconsistently declares BSD with TODO metadata.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/rml63--a0206cff7c74.glb) (version `a0206cff7c74`), or rebuild it with `python -m gri_models.build =rml63`.
- Size: 1.072 m tall, 28868 triangles, 156 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/rml63/`](../../review/rml63/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
