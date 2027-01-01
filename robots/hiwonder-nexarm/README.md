# Hiwonder NexArm 3D model

**Model shown:** NexArm – standalone arm with parallel gripper  
Interactive 3D, specs and sources: [Hiwonder NexArm on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-nexarm#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-nexarm) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder / Google DeepMind |
| Published as | a research lab model |
| Repository | [google-deepmind/mujoco_menagerie](https://github.com/google-deepmind/mujoco_menagerie) at commit [`0b8773ab17a2`](https://github.com/google-deepmind/mujoco_menagerie/tree/0b8773ab17a2472e819ac366cd9f73d4df352435) |
| File | [`hiwonder_nexarm/scene.xml`](https://github.com/google-deepmind/mujoco_menagerie/blob/0b8773ab17a2472e819ac366cd9f73d4df352435/hiwonder_nexarm/scene.xml) (MJCF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, gripper) for the 3D viewer; 0 documented joints kept.
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Motion: 7 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint1, joint2, joint3, joint4, joint5, left_jaw_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The view shows the arm and gripper in a fixed pose. It uses a simplified research model based on Hiwonder’s files. The optional camera, wiring, separate leader arm and kit accessories are not shown.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-nexarm--5754cb3c6055.glb) (version `5754cb3c6055`), or rebuild it with `python -m gri_models.build =hiwonder-nexarm`.
- Size: 0.35 m tall, 151086 triangles, 754 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-nexarm/`](../../review/hiwonder-nexarm/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
