# DexForce W1-Pro 3D model

**Model shown:** W1 Pro – mobile base and bare wrists, v030 simulation  
Interactive 3D, specs and sources: [DexForce W1-Pro on Global Robot Index](https://globalrobotindex.com/en/robots/dexforce-w1-pro#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dexforce-w1-pro) · [all DexForce robots](https://globalrobotindex.com/en/companies/dexforce-technology) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | DexForce Technology Co., Ltd. |
| Published as | the manufacturer's own model files |
| Original download | [w1.zip](https://huggingface.co/datasets/DexForceAI/embodichain_data/resolve/8b36610f881853d498b299ad18f50922c2a10f53/dexforce_w1/v030/w1.zip) (pinned by SHA-256) |
| Member | `w1/robot.urdf` (archive SHA-256 `5ee5109781efde2c1b57e9d5a544f4eec4dcfd2f591832bd4cb4edf873a51286`) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 5 component groups (base, torso, head, arm, wrist) for the 3D viewer; 0 documented joints kept.
- Colours: darkest neutral finishes lifted to display grey 0.23 for contrast
- Motion: 20 joints are excluded from animation by the package motion filter, which animates only the joints it matches (ANKLE, KNEE, BUTTOCK, WAIST, NECK1, NECK2, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** DexForce’s v030 mobile body ends at the wrist mounts. The hands in the photo are optional. The file has 20 body joints. The 34-axis specification also counts two drive wheels and two six-axis hands. Wheels are fixed to the base here. Its bumper spans 559 mm around a 550 mm cover. The head lenses, front sensor, ports, vents, fasteners, markings and finishes are simplified. Static pose.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dexforce-w1-pro--e46c5366ee4a.glb) (version `e46c5366ee4a`), or rebuild it with `python -m gri_models.build =dexforce-w1-pro`.
- Size: 1.636 m tall, 220000 triangles, 1097 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dexforce-w1-pro/`](../../review/dexforce-w1-pro/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
