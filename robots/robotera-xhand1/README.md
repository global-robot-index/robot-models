# Robotera XHAND1 3D model

**Model shown:** XHAND1 – left hand (MH2.25)  
Interactive 3D, specs and sources: [Robotera XHAND1 on Global Robot Index](https://globalrobotindex.com/en/robots/robotera-xhand1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotera-xhand1) · [all Robotera robots](https://globalrobotindex.com/en/companies/robotera) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RobotEra / Beijing Xingdongjiyuan Co. Ltd. |
| Published as | the manufacturer's own model files |
| Repository | [roboterax/xhand1](https://github.com/roboterax/xhand1) at commit [`bbe9d1a9c5d2`](https://github.com/roboterax/xhand1/tree/bbe9d1a9c5d291b6f37230707119ab635d08e7d4) |
| File | [`downloads/XHAND1_URDF_MH2.25_20261118_MIT.zip`](https://github.com/roboterax/xhand1/blob/bbe9d1a9c5d291b6f37230707119ab635d08e7d4/downloads/XHAND1_URDF_MH2.25_20261118_MIT.zip) (URDF) |
| Member | `xhand_left/urdf/xhand_left.urdf` (archive SHA-256 `3f80f364aa63aae723d20a7ab5ad8c8b8e5bea54887e24ffa28ca80c293c1117`) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, thumb, fingers) for the 3D viewer; 0 documented joints kept.
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Colours: one main colour per part as shown in the maker's photo for left_hand_thumb_sensor_link, left_hand_index_sensor_link, left_hand_mid_sensor_link, left_hand_ring_sensor_link, left_hand_pinky_sensor_link
- Motion: 12 joints are excluded from animation by the package motion filter, which animates only the joints it matches (left_hand_thumb_bend_joint, left_hand_thumb_rota_joint1, left_hand_thumb_rota_joint2, left_hand_index_bend_joint, left_hand_index_joint1, left_hand_index_joint2, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** RobotEra’s left hand is shown in a fixed pose with the thumb extended. The wrist mount is included, but the maker’s model leaves the rectangular electrical connector out and simplifies the mounting face. Small cylinders at the fingertips are reference markers. The dark fingertip pads, screws and finish are simplified.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robotera-xhand1--6c8a58c7bdb4.glb) (version `6c8a58c7bdb4`), or rebuild it with `python -m gri_models.build =robotera-xhand1`.
- Size: 0.208 m tall, 175892 triangles, 890 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotera-xhand1/`](../../review/robotera-xhand1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
