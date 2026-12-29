# PAL Robotics TIAGo OMNI Base 3D model

**Model shown:** TIAGo OMNI Base — four mecanum wheels, two SICK TIM571 laser sensors  
Interactive 3D, specs and sources: [PAL Robotics TIAGo OMNI Base on Global Robot Index](https://globalrobotindex.com/en/robots/pal-robotics-tiago-omni-base#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/pal-robotics-tiago-omni-base) · [all PAL Robotics robots](https://globalrobotindex.com/en/companies/pal-robotics) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | PAL Robotics |
| Published as | the manufacturer's own model files |
| Repository | [pal-robotics/omni_base_robot](https://github.com/pal-robotics/omni_base_robot) at commit [`70fa272c16da`](https://github.com/pal-robotics/omni_base_robot/tree/70fa272c16daf2147b5827948fb90bc6e30f9478) |
| File | [`omni_base_description/robots/omni_base.urdf.xacro`](https://github.com/pal-robotics/omni_base_robot/blob/70fa272c16daf2147b5827948fb90bc6e30f9478/omni_base_description/robots/omni_base.urdf.xacro) (Xacro) |
| Also uses | `pal_urdf_utils` from [pal-robotics/pal_urdf_utils](https://github.com/pal-robotics/pal_urdf_utils/tree/f5871001173e140b48d7a41debf04cc76babf1d2/.) at `f5871001173e` (Apache-2.0) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (sensor, body, wheel) for the 3D viewer; 4 documented joints kept.
- Xacro package pal_urdf_utils taken from https://github.com/pal-robotics/pal_urdf_utils at f5871001173e
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** The maker’s TIM571 laser descriptions reuse TIM551 shell geometry. No camera or raised add-on module is fitted. The source does not identify a hardware revision or serial-number range. The unscaled source assembly measures about 716 × 497 × 330 mm, versus the advertised 720 × 500 × 310 mm. The source geometry is retained without dimensional correction.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/pal-robotics-tiago-omni-base--053f59888eec.glb) (version `053f59888eec`), or rebuild it with `python -m gri_models.build =pal-robotics-tiago-omni-base`.
- Size: 0.33 m tall, 54346 triangles, 324 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/pal-robotics-tiago-omni-base/`](../../review/pal-robotics-tiago-omni-base/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
