# Pollen Reachy Mini 3D model

**Model shown:** Reachy Mini (Pollen Robotics model "reachy_mini"; the wireless and Lite versions share the body)  
Specs, photos and sources: [Pollen Reachy Mini on Global Robot Index](https://globalrobotindex.com/en/robots/pollen-robotics-reachy-mini).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pollen-robotics-reachy-mini) · [all Pollen robots](https://globalrobotindex.com/en/companies/pollen-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Pollen Robotics (reachy_mini) |
| Published as | the manufacturer's own model files |
| Repository | [pollen-robotics/reachy_mini](https://github.com/pollen-robotics/reachy_mini) at commit [`a4e5fcac1ef0`](https://github.com/pollen-robotics/reachy_mini/tree/a4e5fcac1ef000889386309bd4e23693f9366ba5) |
| File | [`src/reachy_mini/descriptions/reachy_mini/urdf/robot_no_collision.urdf`](https://github.com/pollen-robotics/reachy_mini/blob/a4e5fcac1ef000889386309bd4e23693f9366ba5/src/reachy_mini/descriptions/reachy_mini/urdf/robot_no_collision.urdf) (URDF) |
| Licence | CC-BY-NC-SA: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (base, body, joint, head) for the 3D viewer; 3 documented joints kept.
- Removed 12 faces of stray surfaces from dummy_torso_yaw (components of <= 12 faces): 12-triangle placeholder box of a dummy frame
- Motion: 27 joints of closed linkages are not animated (passive_1_z, passive_1_y, passive_1_x, stewart_1, passive_2_z, passive_2_y, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The six head motors drive a closed rod linkage that the published model cannot move, so only the body rotation and the two antennas move here.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =pollen-robotics-reachy-mini`.
- Size: 0.39 m tall, 220000 triangles, 1128 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pollen-robotics-reachy-mini/`](../../review/pollen-robotics-reachy-mini/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
