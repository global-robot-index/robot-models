# Techman TM25S — standard-source candidate, held

No-render build of the official **standard TM25S**, with its eye-in-hand
camera, from `TechmanRobotInc/TM_Cobots_ROS2_Description` at
`377e2aacd95318903bc293bf694a044801e78128`.
Entry: `tm_description/cobot_s/tm25s_description/xacro/tm25s.urdf.xacro`.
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

This build follows the requested `tm25s` source, without substituting another
variant. **Retail FT equivalence remains a hold.** A fixed `ft_frame` in the
URDF is only a coordinate frame; it is not evidence of sensor geometry.
The database has not been edited.

No retail overall bounding dimensions or mounting-footprint dimensions were
located in the captured product page/catalogue, and the listing has no such
fields. Source dimensions and the built zero-pose bounds are recorded without
rescaling. Arm reach is not interchangeable with pose bounding-box height.
Inertial masses in a simulation description are not a verified product weight.

## Camera and accessories

The maker's pinned source guide identifies the standard configuration as
including the eye-in-hand camera. Standard and X visual meshes share link0
through link5 exactly; link6 differs. Camera geometry is therefore retained
within the standard tool-link visual, not exposed as a separate articulation
or camera body. The arm's integral mounting base is included. No external
pedestal, controller, pendant, gripper or workcell accessory is modelled.
Nothing has been cut out, repaired speculatively or added.

The captured maker product image shows a camera and tool-end assembly; it is
reference evidence, not proof that this non-FT source matches that retail
assembly. It is a maker product illustration, not a verified physical photograph.

## State

Version **`fea5ef0e29a6`**: seven bodies, six joints, 91,226 faces,
471,516-byte GLB. All eight automatic build checks passed.
Zero-pose bounds (width, depth, height): **0.256 × 0.621 × 2.188 m**.
Source inertial sum: **79.201 kg**, versus the maker/listing's 82.1 kg;
neither inertial data nor geometry was adjusted.

Built with the original toolkit venv and `--no-render`. Bilingual visitor
limitations replace the original invalid string entries; GLB bytes are unchanged.
Packet renders are generated separately for future review. No reviewer inference,
gate/runtime/site change or publication is authorized by this package.
See `ft-evidence.md` for exact FT quotes and the 39 mm distal-offset difference.
Keep held for the variant/specification differences and future
independent visual/evidence review. Raw maker reference files stay locally in
`review/techman-tm25s/sources/`; their URLs and hashes are tracked in the audit.
