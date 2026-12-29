# KingKong Jumper 3D model

**Model shown:** Jumper engineering-prototype/reference exterior shown in current maker pre-order imagery  
Interactive 3D, specs and sources: [KingKong Jumper on Global Robot Index](https://globalrobotindex.com/en/robots/kingkong-jumper#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/kingkong-jumper) · [all KingKong robots](https://globalrobotindex.com/en/companies/kingkong) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | KingKong Robotics |
| Published as | the manufacturer's own model files |
| Repository | [KingKongRobotics/jumper](https://github.com/KingKongRobotics/jumper) at commit [`198686eac0d1`](https://github.com/KingKongRobotics/jumper/tree/198686eac0d188815d0943e9fee50de415edc80a) |
| File | [`assets/jumper/urdf/jumper/urdf/jumper.urdf`](https://github.com/KingKongRobotics/jumper/blob/198686eac0d188815d0943e9fee50de415edc80a/assets/jumper/urdf/jumper/urdf/jumper.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (body, arm, gripper, leg, foot) for the 3D viewer; 22 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Engineering-prototype/reference exterior shown in current maker pre-order imagery. Final production appearance is unverified; shipped color, finish and structural details may vary. Source model mass is 2.543 kg versus advertised 1.8 kg and documented 2.8 kg engineering prototype. Source inertial values are retained, not validated product weight. The screen remains static, without invented display graphics. Maker HOME pose measures approximately 369 × 415 × 178 mm; advertised dimensions are 400 × 400 × 200 mm with no specified pose. Geometry is not resized to match nominal dimensions.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/kingkong-jumper--af9c05cebf7c.glb) (version `af9c05cebf7c`), or rebuild it with `python -m gri_models.build =kingkong-jumper`.
- Size: 0.178 m tall, 220000 triangles, 1148 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/kingkong-jumper/`](../../review/kingkong-jumper/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
