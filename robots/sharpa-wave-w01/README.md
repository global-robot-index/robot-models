# Sharpa Wave W01 3D model

**Model shown:** Wave W01 – right hand, standalone  
Interactive 3D, specs and sources: [Sharpa Wave W01 on Global Robot Index](https://globalrobotindex.com/en/robots/sharpa-wave-w01#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/sharpa-wave-w01) · [all Sharpa robots](https://globalrobotindex.com/en/companies/sharpa) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Sharpa Group |
| Published as | the manufacturer's own model files |
| Repository | [sharpa-robotics/sharpa-urdf-usd-xml](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml) at commit [`8007f8aba499`](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml/tree/8007f8aba499373bf6cae0e5c2d8fd10148cae36) |
| File | [`wave_01/sharpa_wave_high_fidelity/right_sharpa_wave_high_fidelity/right_sharpa_wave.xml`](https://github.com/sharpa-robotics/sharpa-urdf-usd-xml/blob/8007f8aba499373bf6cae0e5c2d8fd10148cae36/wave_01/sharpa_wave_high_fidelity/right_sharpa_wave_high_fidelity/right_sharpa_wave.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, thumb, fingers) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.61, 0.63, 0.68, 1]
- Colours: one main colour per part as shown in the maker's photo for right_thumb_DP, right_index_DP, right_middle_DP, right_ring_DP, right_pinky_DP
- Motion: 22 joints are excluded from animation by the package motion filter, which animates only the joints it matches (right_thumb_CMC_FE, right_thumb_CMC_AA, right_thumb_MCP_FE, right_thumb_MCP_AA, right_thumb_IP, right_index_MCP_FE, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Right hand with thumb spread beyond the nominal palm width. The palm curves inward near the thumb and has no flat cover. The wrist ends at the rim, without the mounting adapter or arm. The maker’s simulation shows simplified fingertips without separate outer rubber pads. A neutral grey finish replaces simulation colours. Markings and ports are approximate. This fixed view does not simulate touch or weight.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/sharpa-wave-w01--ac4aad85875b.glb) (version `ac4aad85875b`), or rebuild it with `python -m gri_models.build =sharpa-wave-w01`.
- Size: 0.204 m tall, 220000 triangles, 1131 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/sharpa-wave-w01/`](../../review/sharpa-wave-w01/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
