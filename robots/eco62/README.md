# RealMan Robotics ECO62 3D model

**Model shown:** ECO62 Standard (ECO62-B) – six-axis arm  
Interactive 3D, specs and sources: [RealMan Robotics ECO62 on Global Robot Index](https://globalrobotindex.com/en/robots/eco62#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/eco62) · [all RealMan Robotics robots](https://globalrobotindex.com/en/companies/realman-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RealMan Robotics |
| Published as | the manufacturer's own model files |
| Repository | [RealManRobot/rm_models](https://github.com/RealManRobot/rm_models) at commit [`cff49bb40f5e`](https://github.com/RealManRobot/rm_models/tree/cff49bb40f5ed0728505c03bff0e521a0dc21acd) |
| File | [`ECO62/robot_model/ECO62-B_robot_model.STEP`](https://github.com/RealManRobot/rm_models/blob/cff49bb40f5ed0728505c03bff0e521a0dc21acd/ECO62/robot_model/ECO62-B_robot_model.STEP) (STEP) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, wrist, arm) for the 3D viewer; 0 documented joints kept.
- Source: STEP ECO62-B_robot_model.STEP, tessellated with Open CASCADE (linear tolerance 0.05 mm-scale units, angular 0.2 rad)
- Kept 14 of 14 parts
- Colours: source colours replaced by one neutral finish [0.84, 0.85, 0.87, 1]
- Colours: one main colour per part as shown in the maker's photo for NAUO14, NAUO12, NAUO10, NAUO8, NAUO6, NAUO5
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Fixed upright pose from RealMan’s ECO62-B drawing package. The orange covers omit the small fasteners. The connectors and antenna are simplified and shown in one colour. Cover and end cap colours are approximate.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/eco62--3abaf79b2c73.glb) (version `3abaf79b2c73`), or rebuild it with `python -m gri_models.build =eco62`.
- Size: 0.514 m tall, 220000 triangles, 1072 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/eco62/`](../../review/eco62/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
