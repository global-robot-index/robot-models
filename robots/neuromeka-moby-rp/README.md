# Neuromeka Moby-RP V3 with Indy7 — independent-review candidate

**Not approved for publication.** The existing licence check is blocked pending review
(`MIT AND Apache-2.0` → `review`). No gate or policy was changed.

## Exact source

- Maker repository: https://github.com/neuromeka-robotics/moby-ros2
- Commit: `8bd5c2a52d155e883e329f294fb87a6930f2aaaa`
- Entry: `moby_description/urdf/moby.urdf.xacro`
- Arguments: `name:=moby moby_type:=moby_rp_v3 sim_gazebo:=false`
- Complete upstream configuration: Indy7, two D435 cameras, two TiM771S LiDARs.
- No gripper or workpiece; the flange is the terminal visible arm part.
- No source geometry edits, sensor removal, scale override or motion filtering.

The proposal lives outside the shared catalog:
`/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode/moby-v3-catalog-entry.py`.
The build called `gri_models.build.build(ENTRY, render=False)` directly.
The reproducible build/audit script is `moby-v3-build-audit.py` in the same temp folder.

## Identity and dimensions

[Official Neuromeka company profile v.250731 ENG, PDF page 23](https://s3.ap-northeast-2.amazonaws.com/landing.neuromeka.com/upload/CompanyProfile/Neuromeka_Company+Profile+v.250731_ENG(youtube).pdf#page=23)
explicitly labels Moby-RP (V3.3), W660 × L960 × H600 mm, 180 kg
(210 kg with Indy), 40 kg platform payload, and Indy7 compatibility.
The payload is **not** the arm payload.

Source chassis, steering and wheel geometry measures approximately
L959.100 × W659.100 × H601.313 mm at zero pose. Complete assembled geometry,
including the upright Indy7, measures approximately 0.959 × 0.659 × 1.736 m.
The 600 mm official height describes the platform, not the assembled manipulator.
This upstream dimensional approximation is disclosed, not rescaled.

The exact photograph embedded as Image169 on that PDF page was extracted unchanged
to `.../opencode/moby-v3-pdf-reference/0-Image169.jpg` for local review. It depicts
an Indy-equipped demonstration with a gripper; the source model contains no gripper.
The photograph is not bundled as a redistributable geometry asset.

## Dependency and kinematic audit

`source-audit.json` records SHA-256, byte count, binary STL triangle validation,
local bounds and every visual/collision reference for all **28 unique STLs**:
26 under `meshes/moby_rp_v3/{visual,collision}` and the two sensor STLs.
No textures, unresolved meshes, historical `moby_rp` assets or dangling links.

The expanded description has 29 links and 28 joints, including 14 moving joints:
four steering revolutes (source ±π limits), four continuous traction joints and
six Indy7 revolutes. All 14 survive conversion with their source types and limits.
There are no source mimic relations. This is a kinematic description, not evidence
of autonomous navigation, safety performance or validated dynamic control.

The GLB has 21 geometry nodes, six groups (base, wheel, arm, wrist, flange, sensor),
220,000 triangles and 1,042,952 bytes. Steering components and traction wheels
share the wheel group while retaining their separate joints. Geometry checks pass;
the licence gate remains failed/review, intentionally unchanged.

## Notices and unresolved questions

- `LICENSE-Neuromeka-MIT.md`: byte-for-byte maker root MIT notice.
- `SOURCE-package.xml`: original BSD-3-Clause package declaration. Its presence is
  recorded without claiming a placeholder, exclusive BSD grant or formal dual licensing.
- `SOURCE-realsense_d435.urdf.xacro`: original Intel-bearing source and notice.
- `LICENSE-Apache-2.0.txt`: complete Apache licence.
- `LICENSE`: combined original root notice, package declaration, original included
  RealSense sources/headers and complete Apache licence declaration.

Two sensor STL derivation/ownership chains remain unverified:
`Realsense_d435.stl` and `Sick_Tim771S.stl`, introduced in
`f43744273229621629cb7eb5ff16f8506868612a` without upstream attribution.
The root MIT grant has no mesh exclusion; no contradictory third-party restriction
was found. A missing file-specific header is not a restriction. The independent
reviewer must judge root-grant coverage and the provenance evidence; this package
does not assert those questions are resolved.

---
Specs, photos and sources of the robot: [Neuromeka Moby-RP on Global Robot Index](https://globalrobotindex.com/en/robots/neuromeka-moby-rp).
