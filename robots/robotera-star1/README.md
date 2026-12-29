# Robotera STAR1 3D model

**Model shown:** STAR1 with XHAND1 hands, upright pose (RobotEra model file "l3_with_hand_fixedpin_xml")  
Interactive 3D, specs and sources: [Robotera STAR1 on Global Robot Index](https://globalrobotindex.com/en/robots/robotera-star1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotera-star1) · [all Robotera robots](https://globalrobotindex.com/en/companies/robotera) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RobotEra (roboterax/models) |
| Published as | the manufacturer's own model files |
| Repository | [roboterax/models](https://github.com/roboterax/models) at commit [`e8660e664e39`](https://github.com/roboterax/models/tree/e8660e664e39e5b80ebb1f252e1b77b0e6929cff) |
| File | [`star1/urdf/l3_with_hand_fixedpin_xml.urdf`](https://github.com/roboterax/models/blob/e8660e664e39e5b80ebb1f252e1b77b0e6929cff/star1/urdf/l3_with_hand_fixedpin_xml.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, head, arm, hand, leg, foot) for the 3D viewer; 55 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robotera-star1--4d95bc21555b.glb) (version `4d95bc21555b`), or rebuild it with `python -m gri_models.build =robotera-star1`.
- Size: 1.706 m tall, 220000 triangles, 1109 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotera-star1/`](../../review/robotera-star1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
