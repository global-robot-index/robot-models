# Orbbec Gemini 335Lg 3D model

**Model shown:** Gemini 335Lg — static source exterior; geometry audit hold  
Specs, photos and sources: [Orbbec Gemini 335Lg on Global Robot Index](https://globalrobotindex.com/en/robots/orbbec-gemini-335lg).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/orbbec-gemini-335lg) · [all Orbbec robots](https://globalrobotindex.com/en/companies/orbbec) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Orbbec 3D Technology, Inc. (2023); SolidWorks URDF exporter metadata retained |
| Published as | the manufacturer's own model files |
| Repository | [orbbec/OrbbecSDK_ROS2](https://github.com/orbbec/OrbbecSDK_ROS2) at commit [`ffba347cadc9`](https://github.com/orbbec/OrbbecSDK_ROS2/tree/ffba347cadc96d0457a91af59fc06cdf86052728) |
| File | [`orbbec_description/urdf/test_gemini_335_Lg.urdf.xacro`](https://github.com/orbbec/OrbbecSDK_ROS2/blob/ffba347cadc96d0457a91af59fc06cdf86052728/orbbec_description/urdf/test_gemini_335_Lg.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static source exterior candidate only. Joint animation, exploded view and internals are disabled. Zero animated joints does not mean zero physical optics, sensors or electronics. Source CAD colours are not verified retail finishes. Hold: source W/H/D envelope 124.0223/29.0289/36.0001 mm agrees closely with maker dimensions. Source retains duplicated optical-frame lens geometry and an IMU mesh mixing a cuboid, four open triangles and a small disconnected fragment; no whole frame is safe to omit based on its name. CAD materials are not verified physical finishes.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =orbbec-gemini-335lg`.
- Size: 0.029 m tall, 172867 triangles, 716 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/orbbec-gemini-335lg/`](../../review/orbbec-gemini-335lg/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
