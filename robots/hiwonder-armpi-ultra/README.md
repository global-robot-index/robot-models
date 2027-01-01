# Hiwonder ArmPi Ultra 3D model

**Model shown:** ArmPi Ultra – arm with depth camera and gripper  
Interactive 3D, specs and sources: [Hiwonder ArmPi Ultra on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-armpi-ultra#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-armpi-ultra) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/ArmPi-Ultra](https://github.com/Hiwonder/ArmPi-Ultra) at commit [`25e62ae59d6b`](https://github.com/Hiwonder/ArmPi-Ultra/tree/25e62ae59d6b2aaa7626e698b885b1be344464fe) |
| File | [`simulations/armpi_ultra_description/urdf/armpi_ultra.xacro`](https://github.com/Hiwonder/ArmPi-Ultra/blob/25e62ae59d6b2aaa7626e698b885b1be344464fe/simulations/armpi_ultra_description/urdf/armpi_ultra.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 4 component groups (base, arm, gripper, sensor) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.57, 0.6, 0.66, 1]
- Colours: one main colour per part as shown in the maker's photo for link1, link2, link3, link4
- Motion: 11 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint1, joint2, joint3, joint4, joint5, r_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** ArmPi Ultra with the wide depth camera. The five arm axes and one gripper drive are held still. The listed 450 mm height refers to an upright arm; this one is bent. Blue and grey distinguish the main parts. The base cover is shown without the circuit boards and ports beneath it. The camera face has no individual lenses. Servo housings, finger links and fasteners are simplified. Loose cables are omitted.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-armpi-ultra--ffff2686ec88.glb) (version `ffff2686ec88`), or rebuild it with `python -m gri_models.build =hiwonder-armpi-ultra`.
- Size: 0.291 m tall, 220000 triangles, 1112 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-armpi-ultra/`](../../review/hiwonder-armpi-ultra/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
