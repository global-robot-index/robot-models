# Carnegie Mellon University LEAP Hand 3D model

**Model shown:** LEAP Hand – original four-digit design  
Interactive 3D, specs and sources: [Carnegie Mellon University LEAP Hand on Global Robot Index](https://globalrobotindex.com/en/robots/carnegie-mellon-university-leap-hand#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/carnegie-mellon-university-leap-hand) · [all Carnegie Mellon University robots](https://globalrobotindex.com/en/companies/carnegie-mellon-university) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | LEAP Hand team / Ananye Agarwal |
| Published as | a research lab model |
| Repository | [leap-hand/LEAP_Hand_Sim](https://github.com/leap-hand/LEAP_Hand_Sim) at commit [`150bc3d4b61f`](https://github.com/leap-hand/LEAP_Hand_Sim/tree/150bc3d4b61fd6619193ba5a8ef209f3609ced89) |
| File | [`assets/leap_hand/robot.urdf`](https://github.com/leap-hand/LEAP_Hand_Sim/blob/150bc3d4b61fd6619193ba5a8ef209f3609ced89/assets/leap_hand/robot.urdf) (URDF) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, fingers, thumb) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.45, 0.46, 0.49, 1]
- Motion: 16 joints are excluded from animation by the package motion filter, which animates only the joints it matches (0, 1, 2, 3, 4, 5, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Original research hand with three fingers and a thumb, shown open without an arm, test mount or external wiring. The simulation simplifies screws, connector contacts, cable ports, brackets and fingertip pads. A single grey finish replaces the simulation colours, including on the light tips. This static view does not model weight or grasp strength.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/carnegie-mellon-university-leap-hand--fe7457956dce.glb) (version `fe7457956dce`), or rebuild it with `python -m gri_models.build =carnegie-mellon-university-leap-hand`.
- Size: 0.247 m tall, 220000 triangles, 1147 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/carnegie-mellon-university-leap-hand/`](../../review/carnegie-mellon-university-leap-hand/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
