# Comau NJ-165-3.0 3D model

**Model shown:** NJ 165-3.0 (Comau model file "nj-165-30")  
Interactive 3D, specs and sources: [Comau NJ-165-3.0 on Global Robot Index](https://globalrobotindex.com/en/robots/comau-nj-165-3-0#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/comau-nj-165-3-0) · [all Comau robots](https://globalrobotindex.com/en/companies/comau) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Comau (COMAU-ROS2-DRIVER) |
| Published as | the manufacturer's own model files |
| Repository | [Comau/COMAU-ROS2-DRIVER](https://github.com/Comau/COMAU-ROS2-DRIVER) at commit [`13af064b7a2b`](https://github.com/Comau/COMAU-ROS2-DRIVER/tree/13af064b7a2b9fc1db3b24fb1d514850903e84cb) |
| File | [`comau_ros2_client/comau_description/nj-165-30_description/robots/nj-165-30_robot.urdf.xacro`](https://github.com/Comau/COMAU-ROS2-DRIVER/blob/13af064b7a2b9fc1db3b24fb1d514850903e84cb/comau_ros2_client/comau_description/nj-165-30_description/robots/nj-165-30_robot.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 6 documented joints kept.
- Mesh path corrected: package://nj_165_30/meshes/link_5.STL -> link_5.STL
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Comau's model files show the main arm links only: cables, hoses and parts mounted on the outside of the real arm (such as balancing or linkage parts) are not included.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/comau-nj-165-3-0--26e3133c7cbd.glb) (version `26e3133c7cbd`), or rebuild it with `python -m gri_models.build =comau-nj-165-3-0`.
- Size: 3.679 m tall, 50856 triangles, 265 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/comau-nj-165-3-0/`](../../review/comau-nj-165-3-0/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
