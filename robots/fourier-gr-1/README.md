# Fourier GR-1 3D model

**Model shown:** GR-1 (GR1T1) with Fourier six-actuator hands  
Specs, photos and sources: [Fourier GR-1 on Global Robot Index](https://globalrobotindex.com/en/robots/fourier-gr-1).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/fourier-gr-1) · [all Fourier robots](https://globalrobotindex.com/en/companies/fourier) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Fourier Intelligence |
| Published as | the manufacturer's own model files |
| Repository | [FFTAI/Wiki-GRx-Models](https://github.com/FFTAI/Wiki-GRx-Models) at commit [`7d96c758f048`](https://github.com/FFTAI/Wiki-GRx-Models/tree/7d96c758f048fe1bf92b3258864d94771ae0c093) |
| File | [`GRX/GR1/gr1t1/urdf/gr1t1_fourier_hand_6dof.urdf`](https://github.com/FFTAI/Wiki-GRx-Models/blob/7d96c758f048fe1bf92b3258864d94771ae0c093/GRX/GR1/gr1t1/urdf/gr1t1_fourier_hand_6dof.urdf) (URDF) |
| Licence | GPL-3.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 6 component groups (torso, leg, foot, arm, head, hand) for the 3D viewer; 54 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** This model shows the GR1T1 version with Fourier hands. Other hand options and the GR-1 Pro revision are not represented. Upstream naming inconsistency: Fourier places this file in its GR1T1 directory, but the URDF robot tag says gr1t2.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =fourier-gr-1`.
- Converted geometry is GPL-3.0: [download corresponding source](https://ajwvkxclddofaxvanhmj.supabase.co/storage/v1/object/public/media/models/sources/fourier-gr-1--411572728c01ca1c-source.tar.gz) (SHA256 `411572728c01ca1ca602f090227181c0e85b71189439e8ab22020202ad64085a`). Retain [LICENSE](LICENSE) and all notices. The converter toolkit remains Apache-2.0.
- Size: 1.613 m tall, 220000 triangles, 1114 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/fourier-gr-1/`](../../review/fourier-gr-1/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
