# Hiwonder ROSpider 3D model

**Model shown:** ROSpider with arm, parallel gripper and depth camera  
Interactive 3D, specs and sources: [Hiwonder ROSpider on Global Robot Index](https://globalrobotindex.com/en/robots/hiwonder-rospider#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/hiwonder-rospider) · [all Hiwonder robots](https://globalrobotindex.com/en/companies/hiwonder) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | Hiwonder |
| Published as | the manufacturer's own model files |
| Repository | [Hiwonder/ROSpider](https://github.com/Hiwonder/ROSpider) at commit [`0df62456a4b9`](https://github.com/Hiwonder/ROSpider/tree/0df62456a4b9d780077ccf8d1a7fb6b177e92e7b) |
| File | [`src/simulations/rospider_description/urdf/rospider.xacro`](https://github.com/Hiwonder/ROSpider/blob/0df62456a4b9d780077ccf8d1a7fb6b177e92e7b/src/simulations/rospider_description/urdf/rospider.xacro) (Xacro) |
| Licence | MIT: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one glTF file (GLB) with simplified, compressed meshes and colours adapted for display.
- Links grouped into 5 component groups (body, leg, sensor, arm, gripper) for the 3D viewer; 0 documented joints kept.
- Tibla_LF and fixed frame end_LF both reference rospider.stp-1/tibla_LF.stp-1 in rospider_description.csv; rendered once on tibla_LF (23146 triangles, max corner difference 1.400 µm).
- Tibla_LM and fixed frame end_LM both reference rospider.stp-1/tibla_LM.stp-1 in rospider_description.csv; rendered once on tibla_LM (23436 triangles, max corner difference 0.262 µm).
- Tibla_LR and fixed frame end_LR both reference rospider.stp-1/tibla_LR.stp-1 in rospider_description.csv; rendered once on tibla_LR (23182 triangles, max corner difference 0.254 µm).
- Tibla_RF and fixed frame end_RF both reference rospider.stp-1/tibla_RF.stp-1 in rospider_description.csv; rendered once on tibla_RF (23058 triangles, max corner difference 2.795 µm).
- Tibla_RM and fixed frame end_RM both reference rospider.stp-1/tibla_RM.stp-1 in rospider_description.csv; rendered once on tibla_RM (23284 triangles, max corner difference 1.923 µm).
- Tibla_RR and fixed frame end_RR both reference rospider.stp-1/tibla_RR.stp-1 in rospider_description.csv; rendered once on tibla_RR (23098 triangles, max corner difference 2.761 µm).
- Colours: source colours replaced by one neutral finish [0.64, 0.67, 0.72, 1]
- Colours: one main colour per part as shown in the maker's photo for gripper_link, r_link, l_link, l_in_link, l_out_link, r_in_link, r_out_link
- Colours: base_link, 374 original faces; Dark insert behind the front OLED window, as in the maker photo. No graphics added.
- Motion: 29 joints are excluded from animation by the package motion filter, which animates only the joints it matches (coxa_LF_joint, femur_LF_joint, tibla_LF_joint, coxa_LM_joint, femur_LM_joint, tibla_LM_joint, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** ROSpider with the arm and depth camera. The 18 leg joints, five arm axes and one gripper drive are shown still. Each lower leg appears once even though the source repeats it at the foot frame. The rear scanner housing is part of the body. The front display is shown blank. The exposed computer boards, side ports and wiring are missing. The camera, servos and fasteners are simplified. Grey shades distinguish parts; the exact sensor versions cannot be identified from this view.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/hiwonder-rospider--050f58e62d36.glb) (version `050f58e62d36`), or rebuild it with `python -m gri_models.build =hiwonder-rospider`.
- Size: 0.423 m tall, 220000 triangles, 1108 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/hiwonder-rospider/`](../../review/hiwonder-rospider/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
