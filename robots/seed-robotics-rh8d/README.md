# Seed Robotics RH8D 3D model

**Model shown:** RH8D – right hand with wrist, forearm and optional fingertip sensors  
Interactive 3D, specs and sources: [Seed Robotics RH8D on Global Robot Index](https://globalrobotindex.com/en/robots/seed-robotics-rh8d#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/seed-robotics-rh8d) · [all Seed Robotics robots](https://globalrobotindex.com/en/companies/seed-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Seed Robotics and Nicolas Frick (NICOL) |
| Published as | the manufacturer's own model files |
| Repository | [seedrobotics/RH8D_description](https://github.com/seedrobotics/RH8D_description) at commit [`2f3e3d3c8c9d`](https://github.com/seedrobotics/RH8D_description/tree/2f3e3d3c8c9d5a2d313ea39f0bcf763e92bdd7c0) |
| File | [`urdf/rh8d_right.urdf`](https://github.com/seedrobotics/RH8D_description/blob/2f3e3d3c8c9d5a2d313ea39f0bcf763e92bdd7c0/urdf/rh8d_right.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (arm, wrist, palm, thumb, fingers) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.48, 0.5, 0.53, 1]
- Motion: 19 joints are excluded from animation by the package motion filter, which animates only the joints it matches (r_wrist_rotation_joint, r_wrist_adduction_joint, r_wrist_flexion_joint, r_thumb_abduction_joint, r_thumb_proximal_joint, r_thumb_medial_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Right hand with wrist and forearm, shown in grey from Seed Robotics’ ROS simulation. The fingertip sensors shown are optional. Their housings, pads, joints, fasteners and connectors are simplified. Internal drives and wiring are not shown. The simulation mass differs from the specified 620 g. This static view does not reproduce mass, tendon coupling or sensor operation.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/seed-robotics-rh8d--65e24d885b11.glb) (version `65e24d885b11`), or rebuild it with `python -m gri_models.build =seed-robotics-rh8d`.
- Size: 0.34 m tall, 220000 triangles, 998 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/seed-robotics-rh8d/`](../../review/seed-robotics-rh8d/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
