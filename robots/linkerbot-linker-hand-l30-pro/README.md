# LinkerBot Linker Hand L30 Pro 3D model

**Model shown:** Linker Hand L30 Pro (right; LinkerBot model file "l30_right", linker-sim-assets v1.0.0)  
Interactive 3D, specs and sources: [LinkerBot Linker Hand L30 Pro on Global Robot Index](https://globalrobotindex.com/en/robots/linkerbot-linker-hand-l30-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/linkerbot-linker-hand-l30-pro) · [all LinkerBot robots](https://globalrobotindex.com/en/companies/linkerbot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | LinkerBot (linker-sim-assets) |
| Published as | the manufacturer's own model files |
| Repository | [linker-bot/linker-sim-assets](https://github.com/linker-bot/linker-sim-assets) at commit [`a2fe2a791839`](https://github.com/linker-bot/linker-sim-assets/tree/a2fe2a7918392664b3459e15a5f755789ae8d1af) |
| File | [`hands/l30/l30_right.urdf`](https://github.com/linker-bot/linker-sim-assets/blob/a2fe2a7918392664b3459e15a5f755789ae8d1af/hands/l30/l30_right.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (wrist, palm, fingers, thumb) for the 3D viewer; 21 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.86, 0.86, 0.86, 1.0]
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The rubber bellows around the thumb root is not part of the published model, and the model is shown in one neutral grey instead of the white and silver finish of the product.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/linkerbot-linker-hand-l30-pro--4fd64ddd8662.glb) (version `4fd64ddd8662`), or rebuild it with `python -m gri_models.build =linkerbot-linker-hand-l30-pro`.
- Size: 0.394 m tall, 220000 triangles, 1093 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/linkerbot-linker-hand-l30-pro/`](../../review/linkerbot-linker-hand-l30-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
