# Techman Robot TM25S 3D model

**Model shown:** TM25S — official FT configuration (camera and integrated force-torque sensor)  
Interactive 3D, specs and sources: [Techman Robot TM25S on Global Robot Index](https://globalrobotindex.com/en/robots/techman-tm25s#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/techman-tm25s) · [all Techman Robot robots](https://globalrobotindex.com/en/companies/techman-robot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | TECHMAN ROBOT INC. (TM_Cobots_ROS2_Description) |
| Published as | the manufacturer's own model files |
| Repository | [TechmanRobotInc/TM_Cobots_ROS2_Description](https://github.com/TechmanRobotInc/TM_Cobots_ROS2_Description) at commit [`377e2aacd953`](https://github.com/TechmanRobotInc/TM_Cobots_ROS2_Description/tree/377e2aacd95318903bc293bf694a044801e78128) |
| File | [`tm_description/cobot_s/tm25s_description/xacro/tm25sft.urdf.xacro`](https://github.com/TechmanRobotInc/TM_Cobots_ROS2_Description/blob/377e2aacd95318903bc293bf694a044801e78128/tm_description/cobot_s/tm25s_description/xacro/tm25sft.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Modelled from Techman's official FT configuration: an arm with an eye-in-hand camera and integrated force-torque sensor. This equipment matches the maker's description of the TM25S as having built-in force sensing. Techman's documents do not explicitly tie the retail TM25S SKU to the tm25sft file name. The FT source's distal joint offset is 39 mm longer than the plain source's; the original FT geometry and dimensions are retained. Only the arm and its integral mounting base are shown. The external pedestal, controller, pendant, gripper and workcell accessories are not included. Original source dimensions and the nominal zero pose are retained without rescaling. The 1,902 mm reach describes the workspace, not the height of the model in this pose. The listing gives 0.03 mm repeatability, whereas the captured maker catalogue gives ±0.05 mm. Source simulation masses total about 79.8 kg for this FT model (79.2 kg for the earlier plain model), versus the listed and maker-specified 82.1 kg. Simulation masses are not a verified product weight.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/techman-tm25s--37324076ffb3.glb) (version `37324076ffb3`), or rebuild it with `python -m gri_models.build =techman-tm25s`.
- Size: 2.188 m tall, 98548 triangles, 495 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/techman-tm25s/`](../../review/techman-tm25s/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
