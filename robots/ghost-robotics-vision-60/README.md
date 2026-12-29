# Ghost Robotics Vision 60 3D model

**Model shown:** Vision 60 V4 base-platform description (decimated maker meshes; source zero pose)  
Specs, photos and sources: [Ghost Robotics Vision 60 on Global Robot Index](https://globalrobotindex.com/en/robots/ghost-robotics-vision-60).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/ghost-robotics-vision-60) · [all Ghost Robotics robots](https://globalrobotindex.com/en/companies/ghost-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Ghost Robotics (ghost_description), preserved by SafeRoboticsLab |
| Published as | a community model |
| Repository | [SafeRoboticsLab/GhostSDK](https://github.com/SafeRoboticsLab/GhostSDK) at commit [`b67ae68ca1b2`](https://github.com/SafeRoboticsLab/GhostSDK/tree/b67ae68ca1b2b1eab65b6e34e59a1631f6260a24) |
| File | [`ghost_description/urdf/vision60.urdf.xacro`](https://github.com/SafeRoboticsLab/GhostSDK/blob/b67ae68ca1b2b1eab65b6e34e59a1631f6260a24/ghost_description/urdf/vision60.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 2 component groups (body, leg) for the 3D viewer; 12 documented joints kept.
- Nonphysical visual marker omitted: toe0, 1 sphere visual(s), radius=0.001 m; Source toe link uses a 1-mm visual sphere at its contact frame; the physical foot is already included in the lower-leg STL, and the separate collision sphere has radius 32.5 mm. Omit only the contact-frame visualization, retaining link and joints. (link and joints retained)
- Nonphysical visual marker omitted: toe1, 1 sphere visual(s), radius=0.001 m; Source toe link uses a 1-mm visual sphere at its contact frame; the physical foot is already included in the lower-leg STL, and the separate collision sphere has radius 32.5 mm. Omit only the contact-frame visualization, retaining link and joints. (link and joints retained)
- Nonphysical visual marker omitted: toe2, 1 sphere visual(s), radius=0.001 m; Source toe link uses a 1-mm visual sphere at its contact frame; the physical foot is already included in the lower-leg STL, and the separate collision sphere has radius 32.5 mm. Omit only the contact-frame visualization, retaining link and joints. (link and joints retained)
- Nonphysical visual marker omitted: toe3, 1 sphere visual(s), radius=0.001 m; Source toe link uses a 1-mm visual sphere at its contact frame; the physical foot is already included in the lower-leg STL, and the separate collision sphere has radius 32.5 mm. Omit only the contact-frame visualization, retaining link and joints. (link and joints retained)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Maker V4 base-platform geometry preserved in a community archive. Sensor-head details, antennas and mounted equipment differ from retail photographs; exact delivered configuration is not asserted. No claim that the unversioned listing is specifically a V4 revision. Source zero-angle folded pose is retained, not a standing-height specification. Four 1-mm contact-frame visual spheres are omitted; physical feet remain in the four lower-leg meshes. Feet are not separate removable parts. Internal hardware and sensor performance are not modeled. Source inertial masses total 39.6 kg, versus the current maker specification of 51 kg tare. Masses and joint parameters are simulation data, not guarantees of 10-kg payload, 2.5-m/s speed, endurance or IP67 protection. Colors are source visualization materials.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =ghost-robotics-vision-60`.
- Size: 0.265 m tall, 149000 triangles, 766 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/ghost-robotics-vision-60/`](../../review/ghost-robotics-vision-60/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
