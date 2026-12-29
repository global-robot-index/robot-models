# Franka Robotics Franka Research 3 3D model, configurator version

**Model shown:** FR3 with the Franka Hand (Franka model file fr3, end effector "franka_hand")  
An add-on version shown in the official configurator on [Franka Robotics Franka Research 3 on Global Robot Index](https://globalrobotindex.com/en/robots/franka-robotics-franka-research-3#configure) for: franka-hand.  
See also: [中文页面](https://globalrobotindex.com/zh/robots/franka-robotics-franka-research-3) · [all Franka Robotics robots](https://globalrobotindex.com/en/companies/franka-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Franka Robotics (franka_description) |
| Published as | the manufacturer's own model files |
| Repository | [frankarobotics/franka_description](https://github.com/frankarobotics/franka_description) at commit [`7aeeddc449ed`](https://github.com/frankarobotics/franka_description/tree/7aeeddc449edf8d62b594f9e36a81da53e7796f9) |
| File | [`robots/fr3/fr3.urdf.xacro`](https://github.com/frankarobotics/franka_description/blob/7aeeddc449edf8d62b594f9e36a81da53e7796f9/robots/fr3/fr3.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, arm, wrist, flange, gripper) for the 3D viewer; 9 documented joints kept.
- Colours: the source files store linear colour values; converted to display (sRGB) values for fr3_link0, fr3_link1, fr3_link2, fr3_link3, fr3_link4, fr3_link5, fr3_link6, fr3_link7, fr3_link8
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Franka publishes model files for three FR3 arm revisions with subtle differences (fr3, fr3v2 and fr3v2_1); this model uses the first, fr3, which may differ in details from the arm you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/franka-robotics-franka-research-3-franka-hand--8eb1dee03059.glb) (version `8eb1dee03059`), or rebuild it with `python -m gri_models.build =franka-robotics-franka-research-3-franka-hand`.
- Size: 0.813 m tall, 220000 triangles, 1093 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/franka-robotics-franka-research-3-franka-hand/`](../../review/franka-robotics-franka-research-3-franka-hand/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
