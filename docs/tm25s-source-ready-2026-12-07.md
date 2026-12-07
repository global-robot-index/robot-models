# TM25S — source-ready, not built

The manufacturer sweep stopped after 58/253 makers when this source passed
the source-eligibility audit. The remaining 195 makers are explicitly unswept
in `registry/manufacturer-geometry-sweep-2026-12-07.json`.

## Exact source

- Listing: `techman-tm25s`, **Techman Robot TM25S**.
- Official repository: https://github.com/TechmanRobotInc/TM_Cobots_ROS2_Description
- Commit: `377e2aacd95318903bc293bf694a044801e78128`.
- Package: `tm_description/cobot_s/tm25s_description`.
- Entry: `xacro/tm25s.urdf.xacro`.
- Geometry-bearing macro: `xacro/macro.tm25s-nominal.urdf.xacro`.
- Select **standard TM25S**, not TM25SX, TM25SFT or TM25SXFT.
  The pinned maker README explicitly maps these four variants separately.
- This is a new source route. The previous hold in
  `registry/source-audit-2026-12-06-five-arms.json` concerned different
  `tmr_ros1`/`tmr_ros2` trees and inaccessible OMRON CAD.

## Verified before any build

23 source/document files (15,145,411 bytes) were downloaded from the commit,
SHA256 recorded and Git blob IDs checked against its untruncated tree.
The standard description references seven visual DAE files and seven collision
STLs. All are present, non-LFS payloads. Each DAE has geometry, metre units
and no external image references. Binary STL lengths and triangle counts
are valid. Includes resolve within the package; the entry explicitly sets
`format="dae"`. Six revolute joints describe the arm; remaining joints are
fixed frames, not additional active axes.

The official geometry/description repository carries a complete BSD-3-Clause
licence, copyright **2026 TECHMAN ROBOT INC.**; the exact package declares
the same licence. No separate asset exception or additional licence was
located in its tree or inspected payloads. Preserve the complete root licence,
copyright, disclaimer and attribution with the derived model and notice.
The generic Blender exporter author field is tool metadata, not an additional
licence grant.

All hashes, references, licence text and verification dispositions are embedded
in the tracked sweep JSON. Static source closure was checked; xacro expansion,
converted geometry and rendered appearance have not been tested.

## Build instructions for a future authorized build

1. Fetch the official repository at the exact commit above and verify the
   recorded source hashes. Retain the standard package directory structure.
2. Register the `tm25s_description` package in a ROS 2 Jazzy-or-newer
   description workspace, as required by the pinned maker README. Use its
   package resource resolution for `$(find tm25s_description)`; do not
   substitute a sibling model to satisfy an unresolved path.
3. Expand only `xacro/tm25s.urdf.xacro`, with:
   `ns:='' prefix:='' color:=emeraldgreen dae_parse_gzskin:=false`.
   The entry supplies DAE format internally. For example, after the package is
   installed and its environment sourced:

   ```sh
   ros2 run xacro xacro \
     "$(ros2 pkg prefix --share tm25s_description)/xacro/tm25s.urdf.xacro" \
     ns:='' prefix:='' color:=emeraldgreen dae_parse_gzskin:=false \
     -o tm25s.urdf
   ```

4. Feed the expanded URDF and exact package meshes into the existing GRI
   conversion pipeline. Preserve source transforms, metre units and six
   revolute joint limits. Use visual DAE geometry, not collision approximations.
   Record the source pin, payload hashes and BSD attribution in provenance.
5. Generate the usual model manifest, reference evidence and rendered review
   packet; run the existing independent visual/evidence and publication gates.
   Source readiness does not replace those checks.

These are instructions only: no command above, model build, rendering,
review inference or publication was performed by this audit.
