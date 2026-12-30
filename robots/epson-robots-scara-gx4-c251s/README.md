# Epson Robots SCARA GX4-C251S 3D model

**Model shown:** SCARA GX4-C251S  
Interactive 3D, specs and sources: [Epson Robots SCARA GX4-C251S on Global Robot Index](https://globalrobotindex.com/en/robots/epson-robots-scara-gx4-c251s#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/epson-robots-scara-gx4-c251s) · [all Epson Robots robots](https://globalrobotindex.com/en/companies/epson-robots) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Epson (epson_robot_description) |
| Published as | the manufacturer's own model files |
| Repository | [Epson-Robots/epson-robot-ros2](https://github.com/Epson-Robots/epson-robot-ros2) at commit [`9b3cdb3acf63`](https://github.com/Epson-Robots/epson-robot-ros2/tree/9b3cdb3acf633f61affcb91a473b272950b718b2) |
| File | [`epson_robot_description/models/GX4-C251S/urdf/epson_robot.urdf.xacro`](https://github.com/Epson-Robots/epson-robot-ros2/blob/9b3cdb3acf633f61affcb91a473b272950b718b2/epson_robot_description/models/GX4-C251S/urdf/epson_robot.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, flange) for the 3D viewer; 4 documented joints kept.
- Shared_visual: j4_link is a direct child of j3_link and carries exactly the same geometry in the same world position; the pieces of j3_link are cleared so the geometry is rendered once (from j4_link), with both links and joints kept
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The overhead cable is grouped with the arm in the parts view. Its protective hose is shown as a smooth loop without ribs.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/epson-robots-scara-gx4-c251s--93a14e02d0a1.glb) (version `93a14e02d0a1`), or rebuild it with `python -m gri_models.build =epson-robots-scara-gx4-c251s`.
- Size: 0.538 m tall, 40808 triangles, 207 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/epson-robots-scara-gx4-c251s/`](../../review/epson-robots-scara-gx4-c251s/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
