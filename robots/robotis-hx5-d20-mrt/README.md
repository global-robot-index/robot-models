# Robotis HX5-D20-MRT 3D model

**Model shown:** HX5-D20-MRT (right, XM335, tactile fingertips; maker geometry hx5_d20_rev2)  
Interactive 3D, specs and sources: [Robotis HX5-D20-MRT on Global Robot Index](https://globalrobotindex.com/en/robots/robotis-hx5-d20-mrt#model3d).  
See also: [中文页面](https://globalrobotindex.com/zh/robots/robotis-hx5-d20-mrt) · [all Robotis robots](https://globalrobotindex.com/en/companies/robotis) · [all 3D models](https://globalrobotindex.com/en/3d-models).

## Original source (credit)

| | |
|---|---|
| Geometry by | ROBOTIS CO., LTD. (robotis_hand) |
| Published as | the manufacturer's own model files |
| Repository | [ROBOTIS-GIT/robotis_hand](https://github.com/ROBOTIS-GIT/robotis_hand) at commit [`7730b76bbac5`](https://github.com/ROBOTIS-GIT/robotis_hand/tree/7730b76bbac51786b122023a7ab2afc17afc7d12) |
| File | [`robotis_hand_description/mujoco/hx5_d20_rev2/hx5_d20_right.xml`](https://github.com/ROBOTIS-GIT/robotis_hand/blob/7730b76bbac51786b122023a7ab2afc17afc7d12/robotis_hand_description/mujoco/hx5_d20_rev2/hx5_d20_right.xml) (MJCF) |
| Licence | Apache-2.0: full text and every notice in [LICENSE](LICENSE) |

All credit for the geometry goes to the authors above. If you reuse this model, keep the [LICENSE](LICENSE) file with it.

## What Global Robot Index changed

- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken from the source materials.
- Links grouped into 3 component groups (palm, thumb, fingers) for the 3D viewer; 20 documented joints kept.
- Exploded view: Visual separation of the documented links; not a disassembly procedure.

**Known limitations:** Uses the maker’s hx5_d20_rev2 geometry. The source also contains an older rev1 with different thumb geometry; the files do not establish a separately named retail generation. The source has 20 independent hinge joints and no mimic coupling. Joint limits are rounded in radians (for example 0.6 rad rather than exactly 35 degrees). Tactile sensing, force performance and control electronics are not simulated by this viewer. Geometry is for visualization, not manufacturing: spread width is about 208.5 mm versus 209.5 mm in the maker drawing; height/depth are about 243.03/65.43 mm versus 243/65.4 mm. Source inertial mass is about 0.920 kg, not the shop’s 0.970 kg or manual’s 1.000 kg. The separately supplied wrist-frame set, cables and accessories are not included.

## Package

- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.
- `model.glb` (not stored in git): [download the live file](https://globalrobotindex.com/models/robotis-hx5-d20-mrt--00884d2e9e54.glb) (version `00884d2e9e54`), or rebuild it with `python -m gri_models.build =robotis-hx5-d20-mrt`.
- Size: 0.243 m tall, 220000 triangles, 1083 KB.
- Fidelity: level 3, engineering description.
- Independent review records: [`review/robotis-hx5-d20-mrt/`](../../review/robotis-hx5-d20-mrt/).

---
Part of [GRI robot-models](../../README.md), the open-source 3D library behind [Global Robot Index](https://globalrobotindex.com).
