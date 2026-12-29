# Petoi Bittle X V2 Robot Dog 3D model

**Model shown:** Bittle shared-body exterior — standard head, no arm; source folded pose  
Specs, photos and sources: [Petoi Bittle X V2 Robot Dog on Global Robot Index](https://globalrobotindex.com/en/robots/petoi-bittle-x-v2-robot-dog).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/petoi-bittle-x-v2-robot-dog) · [all Petoi robots](https://globalrobotindex.com/en/companies/petoi) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Aman Jiwani (ROS simulation contribution); PetoiCamp maintainers; cc (repository MIT notice); Toshinori Kitamura (exporter notice) |
| Published as | a community model |
| Repository | [PetoiCamp/ros_opencat](https://github.com/PetoiCamp/ros_opencat) at commit [`85962928970e`](https://github.com/PetoiCamp/ros_opencat/tree/85962928970ee47f38d53cad56f8e304863a87f5) |
| File | [`petoi_ROS_model_docs/bittle_ros/bittle_description/urdf/bittle.xacro`](https://github.com/PetoiCamp/ros_opencat/blob/85962928970ee47f38d53cad56f8e304863a87f5/petoi_ROS_model_docs/bittle_ros/bittle_description/urdf/bittle.xacro) (Xacro) |
| Also uses | `bittle_description` from [PetoiCamp/ros_opencat](https://github.com/PetoiCamp/ros_opencat/tree/85962928970ee47f38d53cad56f8e304863a87f5/petoi_ROS_model_docs/bittle_ros/bittle_description) at `85962928970e` (MIT) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Xacro package bittle_description taken from https://github.com/PetoiCamp/ros_opencat at 85962928970e
- Motion: 9 joints are excluded from animation by the package motion filter, which animates only the joints it matches (neck_joint, shrfs_joint, shrft_joint, shrrs_joint, shrrt_joint, shlfs_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shared Bittle body in the supplied folded pose, standard head and no arm. Uniform source-gray materials differ from retail colors. Exterior reference only: servo feedback, gear material, wiring and BiBoard internals are not verified. Joint animation and exploded view are disabled; the real robot has nine powered joints.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =petoi-bittle-x-v2-robot-dog`.
- Size: 0.088 m tall, 220000 triangles, 1126 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/petoi-bittle-x-v2-robot-dog/`](../../review/petoi-bittle-x-v2-robot-dog/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
