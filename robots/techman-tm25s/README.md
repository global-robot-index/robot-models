# Techman TM25S — official FT configuration candidate

No-render build of the official **TM25S FT configuration**, with its eye-in-hand
camera and integrated force-torque sensor, from `TechmanRobotInc/TM_Cobots_ROS2_Description` at
`377e2aacd95318903bc293bf694a044801e78128`.
Entry: `tm_description/cobot_s/tm25s_description/xacro/tm25sft.urdf.xacro`.
The seven original DAE visuals, nominal transforms and six revolute joints
are retained. The package uses the complete maker BSD-3-Clause notice in
`LICENSE`. Source evidence and build checks are recorded in `source-audit.json`.

## Correction to the earlier source search

`registry/source-audit-2026-12-06-five-arms.json` found no exact TM25S in the
then-inspected `tmr_ros1` and `tmr_ros2` repositories. This **different official
repository and pinned standard TM25S package** supersede that geometry-absence
finding. Existing live TM models retain their previous `tmr_ros2` pin.
The discovery audit established source availability, not retail-variant
equivalence or approval to publish.

## Identity and specification differences

The archived maker TM25S page and its linked October 2025 catalogue agree with
the listing on **25 kg payload, 1,902 mm reach and 82.1 kg weight**. The
catalogue states **±0.05 mm repeatability**, while the listing stores 0.03 mm.
The catalogue and product page specify force sensing as standard for retail
TM25S. However, the pinned source guide explicitly distinguishes:

- `tm25s`: standard, integrated camera, no FT module;
- `tm25sx`: no camera;
- `tm25sft`: camera plus FT module;
- `tm25sxft`: FT module without camera.

This build replaces the earlier plain configuration with the complete official
`tm25sft` entry and meshes, per the user's equipment-match decision.
Camera plus integrated FT sensor matches the maker's retail description.
Techman's documents do not explicitly tie the retail SKU to this file name;
that caveat remains disclosed. A fixed `ft_frame` alone is not proof of sensor
geometry; the FT guide, macro and meshes establish the selected configuration.
The database has not been edited.

No retail overall bounding dimensions or mounting-footprint dimensions were
located in the captured product page/catalogue, and the listing has no such
fields. Source dimensions and the built zero-pose bounds are recorded without
rescaling. Arm reach is not interchangeable with pose bounding-box height.
Inertial masses in a simulation description are not a verified product weight.

## Camera and accessories

The maker's pinned source guide identifies FT as including the eye-in-hand
camera and integrated force-torque sensor. These are retained in the FT
tool-link geometry, not exposed as additional active joints.
The arm's integral mounting base is included. No external
pedestal, controller, pendant, gripper or workcell accessory is modelled.
Nothing has been cut out, repaired speculatively or added.

The captured maker product image shows a camera and tool-end assembly; it is
reference evidence, not an independent visual review of this build.
It is a maker product illustration, not a verified physical photograph.

## State

Version **`37324076ffb3`**: seven bodies, six joints, 98,548 faces,
506,504-byte GLB. All eight automatic build checks passed.
Zero-pose bounds (width, depth, height): **0.256 × 0.621 × 2.188 m**.
FT source inertial sum: **79.772 kg** (earlier plain source: 79.201 kg),
versus the maker/listing's 82.1 kg;
neither inertial data nor geometry was adjusted.

Built with the original toolkit venv and `--no-render`. Bilingual visitor
limitations remain `{en, zh}` dictionaries and describe the selected FT equipment.
Packet renders are generated separately for future review. No reviewer inference,
gate/runtime/site change or publication is authorized by this package.
See `ft-evidence.md` for exact FT quotes and the 39 mm distal-offset difference.
Candidate only, pending independent visual/evidence review; the SKU/file
mapping caveat and specification discrepancies are disclosed.
Raw maker reference files stay locally in
`review/techman-tm25s/sources/`; their URLs and hashes are tracked in the audit.
