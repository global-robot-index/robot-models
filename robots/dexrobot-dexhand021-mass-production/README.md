# DexRobot DexHand021 Mass Production 3D model

**Model shown:** DexHand021 Mass Production (left; static exterior, articulation disabled)  
Interactive 3D, specs and sources: [DexRobot DexHand021 Mass Production on Global Robot Index](https://globalrobotindex.com/en/robots/dexrobot-dexhand021-mass-production#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/dexrobot-dexhand021-mass-production) · [all DexRobot robots](https://globalrobotindex.com/en/companies/dexrobot) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | DexRobot Co., Ltd. (dexrobot_urdf) |
| Published as | the manufacturer's own model files |
| Repository | [DexRobot/dexrobot_urdf](https://github.com/DexRobot/dexrobot_urdf) at commit [`eb5ecde3c71d`](https://github.com/DexRobot/dexrobot_urdf/tree/eb5ecde3c71d5e88964d4bc37685bdaafea8e949) |
| File | [`urdf/dexhand021_left.urdf`](https://github.com/DexRobot/dexrobot_urdf/blob/eb5ecde3c71d5e88964d4bc37685bdaafea8e949/urdf/dexhand021_left.urdf) (URDF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 1 component groups (hand) for the 3D viewer; 0 documented joints kept.
- Nonphysical visual marker omitted: l_f_link1_tip, 1 sphere visual(s), radius=0.002 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link2_tip, 1 sphere visual(s), radius=0.002 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link3_tip, 1 sphere visual(s), radius=0.002 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link4_tip, 1 sphere visual(s), radius=0.002 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link5_tip, 1 sphere visual(s), radius=0.002 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link1_pad, 1 box visual(s), size=0.012 0.001 0.006 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link2_pad, 1 box visual(s), size=0.012 0.001 0.006 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link3_pad, 1 box visual(s), size=0.012 0.001 0.006 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link4_pad, 1 box visual(s), size=0.012 0.001 0.006 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Nonphysical visual marker omitted: l_f_link5_pad, 1 box visual(s), size=0.012 0.001 0.006 m; Maker README identifies nonphysical visualization/policy-target markers. (link and joints retained)
- Motion: 20 joints of closed linkages are not animated (l_f_joint1_1, l_f_joint1_2, l_f_joint1_3, l_f_joint1_4, l_f_joint2_1, l_f_joint2_2, ...)
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Static exterior only: articulation, exploded view and internals are disabled. The maker lists 19 total DoF; its SDK describes 12 active DoF. The URDF contains 20 revolute entries and omits physical coupling, so it is not used to demonstrate independent joint motion. This is not a zero-DoF hand. Five fingertip spheres and five fingerpad boxes are nonphysical training/visualization markers and must be omitted. Physical meshes and source units are retained; marker-free height is approximately 292.615 mm versus the maker’s 292.6 mm nominal length. Tactile sensing and force performance are not simulated.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/dexrobot-dexhand021-mass-production--71c12556df6f.glb) (version `71c12556df6f`), or rebuild it with `python -m gri_models.build =dexrobot-dexhand021-mass-production`.
- Size: 0.293 m tall, 220000 triangles, 1174 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/dexrobot-dexhand021-mass-production/`](../../review/dexrobot-dexhand021-mass-production/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
