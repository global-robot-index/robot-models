# Comau NJ4-170-2.9 3D model

**Model shown:** NJ4 170-2.9 (Comau model file "nj4-170-29")  
Interactive 3D, specs and sources: [Comau NJ4-170-2.9 on Global Robot Index](https://globalrobotindex.com/en/robots/comau-nj4-170-2-9#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/comau-nj4-170-2-9) · [all Comau robots](https://globalrobotindex.com/en/companies/comau) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Comau (COMAU-ROS2-DRIVER) |
| Published as | the manufacturer's own model files |
| Repository | [Comau/COMAU-ROS2-DRIVER](https://github.com/Comau/COMAU-ROS2-DRIVER) at commit [`13af064b7a2b`](https://github.com/Comau/COMAU-ROS2-DRIVER/tree/13af064b7a2b9fc1db3b24fb1d514850903e84cb) |
| File | [`comau_ros2_client/comau_description/nj4-170-29_description/robots/nj4-170-29_robot.urdf.xacro`](https://github.com/Comau/COMAU-ROS2-DRIVER/blob/13af064b7a2b9fc1db3b24fb1d514850903e84cb/comau_ros2_client/comau_description/nj4-170-29_description/robots/nj4-170-29_robot.urdf.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, arm, wrist, flange) for the 3D viewer; 7 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Comau's model files show the main arm links only: cables, hoses and parts mounted on the outside of the real arm (such as balancing or linkage parts) are not included. Comau's files colour this arm grey; the real robot is painted Comau orange. Comau's model file for this arm takes its shapes from a folder named after AURA (nj4-170-aura), Comau's collaborative arm, so details may differ from the NJ4 170-2.9 you receive.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/comau-nj4-170-2-9--e022077dd91f.glb) (version `e022077dd91f`), or rebuild it with `python -m gri_models.build =comau-nj4-170-2-9`.
- Size: 3.645 m tall, 59628 triangles, 310 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/comau-nj4-170-2-9/`](../../review/comau-nj4-170-2-9/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
