# Hiwonder ClawPi 3D model

**Model shown:** ClawPi – Mecanum chassis with LiDAR and front claw  
Interactive 3D, specs and sources: [Hiwonder ClawPi on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-clawpi#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-clawpi) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/ClawPi](https://github.com/Hiwonder/ClawPi) at commit [`fcc6053c1955`](https://github.com/Hiwonder/ClawPi/tree/fcc6053c1955e01686718bfc4b7daeafa50f6756) |
| File | [`src/simulations/clawpi_description/urdf/clawpi.xacro`](https://github.com/Hiwonder/ClawPi/blob/fcc6053c1955e01686718bfc4b7daeafa50f6756/src/simulations/clawpi_description/urdf/clawpi.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 3 component groups (base, sensor, gripper) for the 3D viewer; 0 documented joints kept.
- Colours: source colours replaced by one neutral finish [0.61, 0.64, 0.68, 1]
- Motion: 0 joints are excluded from animation by the package motion filter, which animates only the joints it matches ()
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** ClawPi with the front claw and LiDAR fitted. The grey model separates the claw and scanner from the chassis. The wheels and camera stay with the body. The real camera can pan and tilt; this view is static. The maker model omits the exposed circuit board stack and side ports visible below the scanner, the screen graphics and the wiring. Rollers, optics and fasteners are simplified.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-clawpi--912f37b69ccd.glb) (version `912f37b69ccd`), or rebuild it with `python -m gri_models.build =hiwonder-clawpi`.
- Size: 0.17 m tall, 194404 triangles, 1019 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-clawpi/`](../../review/hiwonder-clawpi/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
