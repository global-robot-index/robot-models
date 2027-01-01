# ROBOTERA XHAND 1 PRO 3D model

**Model shown:** XHAND1 Pro – right hand (URDF V1.1)  
Interactive 3D, specs and sources: [ROBOTERA XHAND 1 PRO on Global Robot Index](https://globalrobotindex.com/en/robots/robotera-xhand-1-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotera-xhand-1-pro) · [all Robotera robots](https://globalrobotindex.com/en/companies/robotera) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RobotEra / Beijing Xingdongjiyuan Co. Ltd. |
| Published as | the manufacturer's own model files |
| Repository | [roboterax/xhand1pro](https://github.com/roboterax/xhand1pro) at commit [`ab3c785889c0`](https://github.com/roboterax/xhand1pro/tree/ab3c785889c0d9a33c9360c7290b325fe3a3e28e) |
| File | [`downloads/XHAND1Pro_URDF.zip`](https://github.com/roboterax/xhand1pro/blob/ab3c785889c0d9a33c9360c7290b325fe3a3e28e/downloads/XHAND1Pro_URDF.zip) (URDF) |
| Member | `xhand_right/urdf/xhand_right.urdf` (archive SHA-256 `c204e40a486a933851743f4b14ed357dbde491fd8ff13ad157c1f4178931409f`) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, thumb, fingers) for the 3D viewer; 0 documented joints kept.
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Motion: 21 joints are excluded from animation by the package motion filter, which animates only the joints it matches (right_hand_thumb_mcp0_joint, right_hand_thumb_mcp1_joint, right_hand_thumb_pip_joint, right_hand_thumb_dip_joint, right_hand_index_mcp0_joint, right_hand_index_mcp1_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** RobotEra’s right hand is shown in a fixed, open pose. The wrist mount, lower palm and extended thumb project beyond the nominal hand dimensions. Small marks in the source model indicate reference frames. The ports, pads and finish are simplified. The view does not simulate weight or touch.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robotera-xhand-1-pro--6a8c6785b798.glb) (version `6a8c6785b798`), or rebuild it with `python -m gri_models.build =robotera-xhand-1-pro`.
- Size: 0.226 m tall, 220000 triangles, 1147 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotera-xhand-1-pro/`](../../review/robotera-xhand-1-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
