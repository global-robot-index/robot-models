# Dexmate Vega 1 U 3D model

**Model shown:** Vega 1 U – stand, wrist sensors and F5D6 hands  
Interactive 3D, specs and sources: [Dexmate Vega 1 U on Global Robot Index](https://globalrobotindex.com/en/robots/dexmate-vega-1-u#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dexmate-vega-1-u) · [all Dexmate robots](https://globalrobotindex.com/en/companies/dexmate) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Dexmate Inc. |
| Published as | the manufacturer's own model files |
| Repository | [dexmate-ai/dexmate-urdf](https://github.com/dexmate-ai/dexmate-urdf) at commit [`ffcc62500fea`](https://github.com/dexmate-ai/dexmate-urdf/tree/ffcc62500fea1e2e7600411b4ec9f3b420bb780a) |
| File | [`robots/humanoid/vega_1u/vega_1u_f5d6.urdf`](https://github.com/dexmate-ai/dexmate-urdf/blob/ffcc62500fea1e2e7600411b4ec9f3b420bb780a/robots/humanoid/vega_1u/vega_1u_f5d6.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 5 component groups (base, torso, head, arm, hand) for the 3D viewer; 0 documented joints kept.
- Colours: darkest neutral finishes lifted to display grey 0.24 for contrast
- Motion: 41 joints are excluded from animation by the package motion filter, which animates only the joints it matches (Lift, torso_flip, head_j1, head_j2, head_j3, L_arm_j1, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Upper body shown on its adjustable wheeled stand, with the optional wrist sensors and F5D6 hands. The hands have dark fingers and different joint covers from the white hands in the photo. The stand is not a powered mobile base. Its adjustments and the accessory fingers are outside the 17 head and arm axes. Static view. Dark finishes are lightened; camera lenses, logos, leads and controls are simplified. No external power cable or stand remote. The listed unit weight excludes the stand.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dexmate-vega-1-u--e1f6060c98f2.glb) (version `e1f6060c98f2`), or rebuild it with `python -m gri_models.build =dexmate-vega-1-u`.
- Size: 1.509 m tall, 220000 triangles, 1138 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dexmate-vega-1-u/`](../../review/dexmate-vega-1-u/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
