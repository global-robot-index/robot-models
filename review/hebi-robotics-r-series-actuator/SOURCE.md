# HEBI R-Series candidate: R8 straight connector

This is a candidate for the existing `hebi-robotics-r-series-actuator`, not a new
listing or a claim that every R-Series actuator has this geometry.

## Listing fit (7 December 2026)

Read-only listing ID `5eb854fc-6e85-4db9-bd7d-e2570b236b43` is named **R-Series
Actuator**, made by HEBI Robotics, category actuator. Its current specs are IP67
and standard 100Mbps Ethernet; no size, dimensions or gear ratio is stipulated.
The catalogue and visitor label explicitly select **R8 straight connector,
gear ratio unspecified**. No listing data was changed.

## Geometry and licence

- Maker repository: <https://github.com/HebiRobotics/hebi_description>
- Commit: `1e2d56fd2531be7c68c17e41a0a3ffae6d95a145`
- File: `meshes/R8.stl`
- SHA256: `64afb7a1f6c51b80a62dfd8614dd9df1279ed8fb9e6530bc8737a0204c47b8ea`
- 1,795,684 bytes; 35,912 triangles; zero degenerate faces.
- Entire named mesh retained byte-for-byte, including all 29 connected shells.
  The shell count is an in-memory welded-vertex topology measurement, not a
  semantic parts list or authorization to split/remove geometry.
- Native bounds: `[-117,-39,0]` to `[39,39,51]` mm. Source Xacro specifies
  `0.001` scale. No fitted rescaling or source-coordinate changes.
- Maker `actuator.xacro` maps R8_3/R8_9/R8_16 to the same R8 mesh. No gear ratio
  is selected for this static exterior. R25 and right-angle variants are not shown.
- Maker `hebi.xacro`, lines 25–28, supplies black RGBA `0.1 0.1 0.1 1`.
- Full supplier Apache-2.0 terms retained unchanged in prepared `LICENSE`.
  SHA256: `59899c6091b540582ed617e8eeaac4919dc985ccfc35459ee9752b699be5205b`.
  Root licence plus description-package declaration covers this maker-hosted
  geometry repository; this is not a driver licence transferred to CAD.
- GRI wrapper/preparation: repository Apache-2.0 `LICENSE` and `NOTICE`.

`prepare.py` verifies pinned bytes, binary STL structure, finite coordinates,
triangle count, units, exact URDF closure and source provenance. It copies the
whole STL unchanged and creates one static link. No joints, animation or explode.
The Git-pinned GRI wrapper is the build entry; adjacent `preparation.json` records
the upstream maker commit, paths, hashes, scale and material evidence.

## Comparison references and redistribution boundary

Maker documentation: <https://docs.hebi.us/hardware.html#r-series-actuators>.
The maker links its CAD repository through <https://cad.hebi.us>.

R8 dimensional drawing at CAD commit
`e5e60dcd41c112154abb19b598df7427ae06891a`, file
`A-2200-08-XX-X_R8_Actuator/A-2200-08.PDF`:
<https://github.com/HebiRobotics/hebi-cad/blob/e5e60dcd41c112154abb19b598df7427ae06891a/A-2200-08-XX-X_R8_Actuator/A-2200-08.PDF>.
SHA256 `8fb0086d8b7b5bb06c1f2f64ea7c0039824fef76db2b099a1f7c390398531b27`.
Drawing R8-Dimensions B.03, sheet 1, states straight-connector envelope
**156 × 78 × 51 mm**, matching all three source-mesh extents. Sheet 2's 139-mm
right-angle configuration is not selected.

The PDF carries a reproduction restriction. It is comparison-only, held in
ignored local `sources/`; do not force-add the PDF or redistribute its images.
Maker photos are also local review references, not Apache-licensed geometry or
public package assets. Public records carry reference URLs and hashes only.
No permission request or transfer of the description-repository licence to the
separate CAD/documentation content is claimed.

## Candidate limitations

Inspection views show simplified/omitted output and rear mounting-hole details
and fasteners relative to maker references. These limitations must remain in
the visitor label/limitations and independent-review packet.

Static supplier exterior with uniform source black material; no ratio, torque,
internals, separate shaft motion, disassembly, manufacturing fit or exact
surface-equivalence claim. Labels, thread detail and surface finishes may differ
from physical hardware. Normal independent visual and evidence reviews remain
required. This preparation does not create an approval or publication record.
