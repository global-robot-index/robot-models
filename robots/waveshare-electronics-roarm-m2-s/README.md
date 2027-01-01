# Waveshare RoArm-M2-S 3D model

**Model shown:** RoArm-M2-S with gripper (EM0)  
Interactive 3D, specs and sources: [Waveshare RoArm-M2-S on Global Robot Index](https://globalrobotindex.com/en/robots/waveshare-electronics-roarm-m2-s#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/waveshare-electronics-roarm-m2-s) · [all Waveshare robots](https://globalrobotindex.com/en/companies/waveshare) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Waveshare |
| Published as | the manufacturer's own model files |
| Original download | [Roarm_ws_em0.zip](https://files.waveshare.com/wiki/RoArm-M2-S/Roarm_ws_em0.zip) (pinned by SHA-256) |
| Member | `roarm_ws_em0/src/roarm/urdf/roarm.urdf` (archive SHA-256 `1acef1b5f7a90fd2b341c5ac718f5b9cc3dcfcac3859f4fac35ca0ac197a67d2`) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 3 component groups (base, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.57, 0.6, 0.64, 1]
- Colours: one main colour per part as shown in the maker's photo for base_link, l4_link
- Motion: 4 joints are excluded from animation by the package motion filter, which animates only the joints it matches (base_to_L1, L1_to_L2, L2_to_L3, L3_to_L4)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Waveshare links this four-axis file as its M2-S gripper model. The package description and a launch comment say M1, but the links and jaw match the M2-S drawing. One jaw is part of the forearm. The table clamp and loose wiring are absent. Electronics, ports and fasteners are simplified. Static pose, illustrative colours.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/waveshare-electronics-roarm-m2-s--e16e8c9ac5dd.glb) (version `e16e8c9ac5dd`), or rebuild it with `python -m gri_models.build =waveshare-electronics-roarm-m2-s`.
- Size: 0.381 m tall, 220000 triangles, 1023 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/waveshare-electronics-roarm-m2-s/`](../../review/waveshare-electronics-roarm-m2-s/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
