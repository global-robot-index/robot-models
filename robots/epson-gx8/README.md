# Epson Robots GX8 3D model

**Model shown:** GX8-C452S — C-generation, 450 mm reach, 200 mm Z stroke, standard tabletop  
Specs, photos and sources: [Epson Robots GX8 on Global Robot Index](https://globalrobotindex.com/en/robots/epson-gx8).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/epson-gx8) · [all Epson Robots robots](https://globalrobotindex.com/en/companies/epson-robots) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Seiko Epson Corporation |
| Published as | the manufacturer's own model files |
| Repository | [Epson-Robots/epson-robot-ros2](https://github.com/Epson-Robots/epson-robot-ros2) at commit [`7ead19a7189e`](https://github.com/Epson-Robots/epson-robot-ros2/tree/7ead19a7189e052ab7fb49fdc6922f484f893cdd) |
| File | [`epson_robot_description/models/GX8-C452S/urdf/epson_robot.urdf.xacro`](https://github.com/Epson-Robots/epson-robot-ros2/blob/7ead19a7189e052ab7fb49fdc6922f484f893cdd/epson_robot_description/models/GX8-C452S/urdf/epson_robot.urdf.xacro) (Xacro) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (base, arm, wrist) for the 3D viewer; 4 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Shows GX8-C452S: C-generation, 450 mm reach, 200 mm Z stroke, standard IP20 tabletop configuration with rear cable routing. It does not depict the original 2022 A-generation, 550/650 mm arms, long-stroke, wall/ceiling, bottom-cable, ESD, cleanroom or IP65 versions. The controller, optional tooling and installation cabling are not represented. Retains Epson’s precise source limits and rounded 1.57-radian visual rotations. J1 is -62 to 242 degrees in the source coordinate convention; J2 is approximately +/-147.250153 degrees rather than the manual +/-147.5 degrees. J3 has no separate visible solid: its translation moves the shaft carried by J4. The shaft is grouped as wrist; no separate flange geometry is invented.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build =epson-gx8`.
- Size: 0.709 m tall, 40000 triangles, 208 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/epson-gx8/`](../../review/epson-gx8/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
