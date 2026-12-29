# Noetix Robotics N2 3D model

**Model shown:** N2 maker simulation configuration (18 moving joints)  
Interactive 3D, specs and sources: [Noetix Robotics N2 on Global Robot Index](https://globalrobotindex.com/en/robots/noetix-n2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/noetix-n2) · [all Noetix Robotics robots](https://globalrobotindex.com/en/companies/noetix-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Noetix Robotics |
| Published as | the manufacturer's own model files |
| Repository | [Noetix-Robotics/noetix_n2_gym](https://github.com/Noetix-Robotics/noetix_n2_gym) at commit [`153aad12dcc4`](https://github.com/Noetix-Robotics/noetix_n2_gym/tree/153aad12dcc44aeafe378efe2f652873b02e0d89) |
| File | [`resources/robots/N2/urdf/N2.urdf`](https://github.com/Noetix-Robotics/noetix_n2_gym/blob/153aad12dcc44aeafe378efe2f652873b02e0d89/resources/robots/N2/urdf/N2.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (torso, arm, hand, leg, foot) for the 3D viewer; 18 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows the manufacturer’s pinned 18-joint simulation configuration with fixed hands. The source does not identify a hardware revision or serial-number range.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/noetix-n2--b9b441a798f2.glb) (version `b9b441a798f2`), or rebuild it with `python -m gri_models.build =noetix-n2`.
- Size: 1.139 m tall, 219999 triangles, 1101 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/noetix-n2/`](../../review/noetix-n2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
