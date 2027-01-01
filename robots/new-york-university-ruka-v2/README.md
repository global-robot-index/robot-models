# New York University RUKA-v2 3D model

**Model shown:** RUKA-v2 – hand with parallel wrist  
Interactive 3D, specs and sources: [New York University RUKA-v2 on Global Robot Index](https://globalrobotindex.com/en/robots/new-york-university-ruka-v2#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/new-york-university-ruka-v2) · [all New York University robots](https://globalrobotindex.com/en/companies/new-york-university) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RUKA-v2 research team |
| Published as | a research lab model |
| Repository | [ruka-hand-v2/RUKA-v2](https://github.com/ruka-hand-v2/RUKA-v2) at commit [`f19818821c90`](https://github.com/ruka-hand-v2/RUKA-v2/tree/f19818821c90f985be30ce3ea7b35e5c5db6b7ce) |
| File | [`assets/robot.urdf`](https://github.com/ruka-hand-v2/RUKA-v2/blob/f19818821c90f985be30ce3ea7b35e5c5db6b7ce/assets/robot.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 4 component groups (wrist, palm, fingers, thumb) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.53, 0.55, 0.58, 1]
- Motion: 21 joints are excluded from animation by the package motion filter, which animates only the joints it matches (index_dip, index_pip, index_mcp, index_splay, mid_dip, mid_pip, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The paper’s hardware diagram and this file give 18 finger and thumb joints, while the project page says 16. The two wrist yokes share a pivot and provide two additional movements. The file simplifies the wrist hardware and pads and omits tendons, separate fasteners, external drives, electronics and the arm. Grey display finish. Several simulation joint limits are narrower than the travel reported in the paper, including at the thumb base. Motion is not shown.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/new-york-university-ruka-v2--c9a9b3110a15.glb) (version `c9a9b3110a15`), or rebuild it with `python -m gri_models.build =new-york-university-ruka-v2`.
- Size: 0.234 m tall, 220000 triangles, 1136 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/new-york-university-ruka-v2/`](../../review/new-york-university-ruka-v2/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
