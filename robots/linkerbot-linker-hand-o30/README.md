# LinkerBot Linker Hand O30 3D model

**Model shown:** Linker Hand O30 (right; model files "linkerhand_O30i", revision 0803)  
Interactive 3D, specs and sources: [LinkerBot Linker Hand O30 on Global Robot Index](https://globalrobotindex.com/en/robots/linkerbot-linker-hand-o30#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/linkerbot-linker-hand-o30) · [all LinkerBot robots](https://globalrobotindex.com/en/companies/linkerbot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | LinkerBot (linkerhand-urdf) |
| Published as | the manufacturer's own model files |
| Repository | [linker-bot/linkerhand-urdf](https://github.com/linker-bot/linkerhand-urdf) at commit [`49f26021b0a9`](https://github.com/linker-bot/linkerhand-urdf/tree/49f26021b0a91ff5c33150df22970c07bb548672) |
| File | [`O30/urdf_0803-right/src/linkerhand_O30i_right.urdf/linkerhand_O30i_right-0803.urdf`](https://github.com/linker-bot/linkerhand-urdf/blob/49f26021b0a91ff5c33150df22970c07bb548672/O30/urdf_0803-right/src/linkerhand_O30i_right.urdf/linkerhand_O30i_right-0803.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, thumb, fingers) for the 3D viewer; 20 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.86, 0.86, 0.86, 1.0]
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The rubber bellows around the thumb root is not part of the published model, and the model is shown in one neutral grey instead of the white and silver finish of the product.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/linkerbot-linker-hand-o30--7fd26a1b049c.glb) (version `7fd26a1b049c`), or rebuild it with `python -m gri_models.build =linkerbot-linker-hand-o30`.
- Size: 0.203 m tall, 220000 triangles, 1121 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/linkerbot-linker-hand-o30/`](../../review/linkerbot-linker-hand-o30/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
