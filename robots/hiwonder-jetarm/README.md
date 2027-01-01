# Hiwonder JetArm 3D model

**Model shown:** JetArm – Jetson Nano ROS 1, GEMINI camera and rear display  
Interactive 3D, specs and sources: [Hiwonder JetArm on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-jetarm#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-jetarm) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/JetArm-ROS](https://github.com/Hiwonder/JetArm-ROS) at commit [`6919badf82bc`](https://github.com/Hiwonder/JetArm-ROS/tree/6919badf82bca464c8fa5ae0994dadcf4a999993) |
| File | [`src/jetarm_6dof_simulate/jetarm_6dof_description/urdf/jetarm_6dof_robot.urdf.xacro`](https://github.com/Hiwonder/JetArm-ROS/blob/6919badf82bca464c8fa5ae0994dadcf4a999993/src/jetarm_6dof_simulate/jetarm_6dof_description/urdf/jetarm_6dof_robot.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 3 component groups (base, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Colours: darkest neutral finishes lifted to display grey 0.28 for contrast
- Motion: 11 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint1, joint2, joint3, joint4, joint5, r_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** JetArm in the Jetson Nano ROS 1 configuration, with the rear display. The five arm axes and claw drive are still. In the maker model the feet span 322.5 mm front to back, shorter than the listed 339 mm. Upright height is 532.7 mm; the arm is bent here. The camera housing is part of the forearm. Its GEMINI label does not confirm the Plus revision. Board details, side ports, screen graphics, wiring, camera vents and individual lenses are omitted. Hiwonder’s product Q&A says about 200 g of lift; its repository says up to 450 g. The conditions are unspecified. This static view cannot confirm payload or installation clearances.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-jetarm--0d5f13f9789c.glb) (version `0d5f13f9789c`), or rebuild it with `python -m gri_models.build =hiwonder-jetarm`.
- Size: 0.35 m tall, 84179 triangles, 433 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-jetarm/`](../../review/hiwonder-jetarm/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
