# Standard Bots Spark 3D model

**Model shown:** Spark – six-axis arm  
Interactive 3D, specs and sources: [Standard Bots Spark on Global Robot Index](https://globalrobotindex.com/en/robots/standard-bots-spark#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/standard-bots-spark) · [all Standard Bots robots](https://globalrobotindex.com/en/companies/standard-bots) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Standard Bots |
| Published as | the manufacturer's own model files |
| Repository | [standardbots/simready-spark](https://huggingface.co/datasets/standardbots/simready-spark) at commit [`a64078b146c8`](https://huggingface.co/datasets/standardbots/simready-spark/tree/a64078b146c8d34f3edbd401fe9fbd8547f15778) |
| File | [`standardbots_spark/spark/standardbots_spark.usd`](https://huggingface.co/datasets/standardbots/simready-spark/blob/a64078b146c8d34f3edbd401fe9fbd8547f15778/standardbots_spark/spark/standardbots_spark.usd) (OpenUSD) |
| Licence | CC-BY-4.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, wrist) for the 3D viewer; 0 documented joints kept.
- OpenUSD default pose: 7 links, 6 revolute joints. Native transforms, visible triangles and material diffuse colours only; no collision guides, textures or simulation.
- Colours: the source files store linear colour values; converted to display (sRGB) values
- Colours: darkest neutral finishes lifted to display grey 0.29 for contrast
- Motion: 6 joints are excluded from animation by the package motion filter, which animates only the joints it matches (joint0, joint1, joint2, joint3, joint4, joint5)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The arm is upright in the maker’s simulation file and folded in the product photo. Static view without tooling, external cables or controller. Dark finishes are lightened. Wrist connectors, ports, flange fasteners, lights and markings are simplified.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/standard-bots-spark--411698d0ff15.glb) (version `411698d0ff15`), or rebuild it with `python -m gri_models.build =standard-bots-spark`.
- Size: 1.113 m tall, 220000 triangles, 1130 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/standard-bots-spark/`](../../review/standard-bots-spark/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
