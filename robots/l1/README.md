# GenisomAI L1 3D model

**Model shown:** GENISOM base L1 (point feet; illustrative standing pose)  
Interactive 3D, specs and sources: [GenisomAI L1 on Global Robot Index](https://globalrobotindex.com/en/robots/l1#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/l1) · [all GenisomAI robots](https://globalrobotindex.com/en/companies/genisomai) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | GENISOM AI / ZsiBot (genisom_model) |
| Published as | the manufacturer's own model files |
| Repository | [zsibot/genisom_model](https://github.com/zsibot/genisom_model) at commit [`e6aa98e22d38`](https://github.com/zsibot/genisom_model/tree/e6aa98e22d38ae3fdf4d448f79820295e78e83a5) |
| File | [`zsl-1/urdf/ZSL-1.urdf`](https://github.com/zsibot/genisom_model/blob/e6aa98e22d38ae3fdf4d448f79820295e78e83a5/zsl-1/urdf/ZSL-1.urdf) (URDF) |
| Licence | BSD-3-Clause: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (body, leg, foot) for the 3D viewer; 12 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Base point-foot L1 only; excludes L1 Maker, EDU sensor/computer equipment and L1-W wheels. Standing pose is illustrative, not a manufacturer-certified operating posture. Source joint effort and velocity values (28) replace zero placeholders in the maker documentation archive; they are preserved from the licensed URDF and are not performance guarantees.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/l1--e2edfd8aa7f1.glb) (version `e2edfd8aa7f1`), or rebuild it with `python -m gri_models.build =l1`.
- Size: 0.414 m tall, 220000 triangles, 1072 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/l1/`](../../review/l1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
