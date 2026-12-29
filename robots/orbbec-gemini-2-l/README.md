# Orbbec Gemini 2 L 3D model

**Model shown:** Gemini 2 L — static source exterior; geometry audit hold  
Specs, photos and sources: [Orbbec Gemini 2 L on Global Robot Index](https://globalrobotindex.com/en/robots/orbbec-gemini-2-l).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/orbbec-gemini-2-l) · [all Orbbec robots](https://globalrobotindex.com/en/companies/orbbec) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Orbbec 3D Technology, Inc. (2023); SolidWorks URDF exporter metadata retained |
| Published as | the manufacturer's own model files |
| Repository | [orbbec/OrbbecSDK_ROS2](https://github.com/orbbec/OrbbecSDK_ROS2) at commit [`ffba347cadc9`](https://github.com/orbbec/OrbbecSDK_ROS2/tree/ffba347cadc96d0457a91af59fc06cdf86052728) |
| File | [`orbbec_description/urdf/test_gemini_2_L.urdf.xacro`](https://github.com/orbbec/OrbbecSDK_ROS2/blob/ffba347cadc96d0457a91af59fc06cdf86052728/orbbec_description/urdf/test_gemini_2_L.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (body) for the 3D viewer; 0 documented joints kept.
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static source exterior candidate only. Joint animation, exploded view and internals are disabled. Zero animated joints does not mean zero physical optics, sensors or electronics. Source CAD colours are not verified retail finishes. Hold: source W/H/D envelope is 124.0000/31.4900/27.6779 mm, exceeding the maker height/depth despite a 124/29/26 mm housing mesh. Optical meshes include open fragments and heavily disconnected faces; the IMU mesh mixes a cuboid with open planes. No mesh omitted.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =orbbec-gemini-2-l`.
- Size: 0.031 m tall, 82384 triangles, 345 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/orbbec-gemini-2-l/`](../../review/orbbec-gemini-2-l/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
