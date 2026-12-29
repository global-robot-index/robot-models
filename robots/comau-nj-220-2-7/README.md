# Comau NJ-220-2.7 3D model

**Model shown:** NJ 220-2.7 (Comau model file "nj220")  
Interactive 3D, specs and sources: [Comau NJ-220-2.7 on Global Robot Index](https://globalrobotindex.com/en/robots/comau-nj-220-2-7#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/comau-nj-220-2-7) · [all Comau robots](https://globalrobotindex.com/en/companies/comau) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Comau (COMAU-ROS2-DRIVER) |
| Published as | the manufacturer's own model files |
| Repository | [Comau/COMAU-ROS2-DRIVER](https://github.com/Comau/COMAU-ROS2-DRIVER) at commit [`13af064b7a2b`](https://github.com/Comau/COMAU-ROS2-DRIVER/tree/13af064b7a2b9fc1db3b24fb1d514850903e84cb) |
| File | [`comau_ros2_client/comau_description/nj220_description/robots/nj220_robot.urdf.xacro`](https://github.com/Comau/COMAU-ROS2-DRIVER/blob/13af064b7a2b9fc1db3b24fb1d514850903e84cb/comau_ros2_client/comau_description/nj220_description/robots/nj220_robot.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Comau's model files show the main arm links only: cables, hoses and parts mounted on the outside of the real arm (such as balancing or linkage parts) are not included. Comau's files colour this arm grey; the real robot is painted Comau orange.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/comau-nj-220-2-7--25c7d33fd6c6.glb) (version `25c7d33fd6c6`), or rebuild it with `python -m gri_models.build =comau-nj-220-2-7`.
- Size: 3.361 m tall, 53686 triangles, 280 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/comau-nj-220-2-7/`](../../review/comau-nj-220-2-7/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
