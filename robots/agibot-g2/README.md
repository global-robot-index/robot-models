# AGIBOT G2 3D model

**Model shown:** AGIBOT G2 with OmniPicker grippers (AgiBot Genie Sim model "g2_crs_omnipicker", crs arms)  
Interactive 3D, specs and sources: [AGIBOT G2 on Global Robot Index](https://globalrobotindex.com/en/robots/agibot-g2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/agibot-g2) · [all AgiBot robots](https://globalrobotindex.com/en/companies/agibot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | AgiBot (genie_sim_robot_model) |
| Published as | the manufacturer's own model files |
| Repository | [AgibotTech/genie_sim_robot_model](https://github.com/AgibotTech/genie_sim_robot_model) at commit [`fb6de335f6a2`](https://github.com/AgibotTech/genie_sim_robot_model/tree/fb6de335f6a293605204a17608cf0b22b1fef6de) |
| File | [`robots/genie/g2/g2_crs_omnipicker.urdf.xacro`](https://github.com/AgibotTech/genie_sim_robot_model/blob/fb6de335f6a293605204a17608cf0b22b1fef6de/robots/genie/g2/g2_crs_omnipicker.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, torso, head, arm, gripper) for the 3D viewer; 46 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** AgiBot publishes G2 model files with two arm versions (crs and crsB) and several end effectors; this model uses the default, crs arms with OmniPicker grippers, which may differ from the robot you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/agibot-g2--58df164d6eea.glb) (version `58df164d6eea`), or rebuild it with `python -m gri_models.build =agibot-g2`.
- Size: 1.795 m tall, 220000 triangles, 1084 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/agibot-g2/`](../../review/agibot-g2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
