# New York University RUKA 3D model

**Model shown:** RUKA – original five-finger hand  
Interactive 3D, specs and sources: [New York University RUKA on Global Robot Index](https://globalrobotindex.com/en/robots/new-york-university-ruka#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/new-york-university-ruka) · [all New York University robots](https://globalrobotindex.com/en/companies/new-york-university) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | RUKA research team (NYU) |
| Published as | a research lab model |
| Repository | [ruka-hand/RUKA](https://github.com/ruka-hand/RUKA) at commit [`fe4f60805e74`](https://github.com/ruka-hand/RUKA/tree/fe4f60805e7415bbeda8e7d49ef6fc094d653c41) |
| File | [`assets/xml/hand_assembly.xml`](https://github.com/ruka-hand/RUKA/blob/fe4f60805e7415bbeda8e7d49ef6fc094d653c41/assets/xml/hand_assembly.xml) (MJCF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, fingers, thumb) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.55, 0.57, 0.59, 1]
- Motion: 16 joints are excluded from animation by the package motion filter, which animates only the joints it matches (Palm_Joint, Index_MCP_Joint, Index_DIP_Joint, Index_PIP_Joint, Middle_MCP_Joint, Middle_DIP_Joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The original RUKA hand, shown open in grey. The physical hand uses 11 motors for 15 finger joints. The simulation controls these joints separately. It simplifies the finger pads and mounting details and leaves out tendons, springs, separate fasteners, the external motor housing and the arm. No motion or grasp strength is simulated here.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/new-york-university-ruka--4805cd6ce9fa.glb) (version `4805cd6ce9fa`), or rebuild it with `python -m gri_models.build =new-york-university-ruka`.
- Size: 0.223 m tall, 54310 triangles, 295 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/new-york-university-ruka/`](../../review/new-york-university-ruka/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
