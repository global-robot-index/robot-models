# UFACTORY xArm 5 3D model

**Model shown:** xArm 5 (xarm_device with dof=5)  
Interactive 3D, specs and sources: [UFACTORY xArm 5 on Global Robot Index](https://globalrobotindex.com/en/robots/ufactory-xarm-5#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ufactory-xarm-5) · [all UFACTORY robots](https://globalrobotindex.com/en/companies/ufactory) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | UFACTORY (xarm_ros2) |
| Published as | the manufacturer's own model files |
| Repository | [xArm-Developer/xarm_ros2](https://github.com/xArm-Developer/xarm_ros2) at commit [`ac736c92b02d`](https://github.com/xArm-Developer/xarm_ros2/tree/ac736c92b02de7ca7e0be6f737d77d46707464d8) |
| File | [`xarm_description/urdf/xarm_device.urdf.xacro`](https://github.com/xArm-Developer/xarm_ros2/blob/ac736c92b02de7ca7e0be6f737d77d46707464d8/xarm_description/urdf/xarm_device.urdf.xacro) (Xacro) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 5 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The arm is shown without its control box. The wrist connector is simplified; the socket detail is omitted.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/ufactory-xarm-5--c319e743593d.glb) (version `c319e743593d`), or rebuild it with `python -m gri_models.build =ufactory-xarm-5`.
- Size: 0.594 m tall, 51421 triangles, 261 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ufactory-xarm-5/`](../../review/ufactory-xarm-5/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
