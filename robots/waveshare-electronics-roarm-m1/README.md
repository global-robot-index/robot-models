# Waveshare RoArm-M1 3D model

**Model shown:** RoArm-M1 with gripper  
Interactive 3D, specs and sources: [Waveshare RoArm-M1 on Global Robot Index](https://globalrobotindex.com/en/robots/waveshare-electronics-roarm-m1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/waveshare-electronics-roarm-m1) · [all Waveshare robots](https://globalrobotindex.com/en/companies/waveshare) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Waveshare |
| Published as | the manufacturer's own model files |
| Original download | [Roarm_ws.zip](https://files.waveshare.com/upload/f/fb/Roarm_ws.zip) (pinned by SHA-256) |
| Member | `roarm_ws/src/roarm/urdf/roarm.urdf` (archive SHA-256 `1482f379f5eb2529d70ef5033d59cc1122482f61fca0d9bdb4e42a95c338964a`) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 4 component groups (base, arm, wrist, gripper) for the 3D viewer; 0 documented joints kept.
- Mimic chains flattened to actuated leaders: L5_1_B_to_L5_3_B
- Colours: source colours replaced by one neutral finish [0.59, 0.62, 0.66, 1]
- Colours: one main colour per part as shown in the maker's photo for base_link, l5_1_A_link, l5_1_B_link, l5_2_A_link, l5_2_B_link, l5_3_A_link, l5_3_B_link
- Motion: 10 joints are excluded from animation by the package motion filter, which animates only the joints it matches (base_to_L1, L1_to_L2, L2_to_L3, L3_to_L4, L4_to_L5_1_A, L4_to_L5_1_B, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The gripper is open as in the dimension drawing. The arm is shown in a fixed pose. The ROS model shows the bracket beside the base without its external electronics or loose wiring. Ports and fasteners are simplified. Colours are illustrative.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/waveshare-electronics-roarm-m1--e6a197a6c496.glb) (version `e6a197a6c496`), or rebuild it with `python -m gri_models.build =waveshare-electronics-roarm-m1`.
- Size: 0.302 m tall, 220000 triangles, 1044 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/waveshare-electronics-roarm-m1/`](../../review/waveshare-electronics-roarm-m1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
