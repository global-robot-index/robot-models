# KUAVO 5-W — held MaxB-reference candidate

Static exterior of the maker's wheeled `biped_s300063` configuration with
BrainCo/qiangnao dexterous hands, in its unchanged folded source-zero pose.
This is not the KUAVO 5 biped or a generic replacement for every 5-W variant.

Source: [LejuRobotics/kuavo-ros-opensource](https://github.com/LejuRobotics/kuavo-ros-opensource),
commit `6e79552e3cd2a627419fa4b87a13c401f780f17c`, entry
`src/kuavo_assets/models/biped_s300063/urdf/biped_s300063.urdf`.
Entry and all 56 STL references were verified against Git objects.

## Display and dimensions

- Orbit only; 56 visual bodies, one whole-robot group, no animated joints.
- Maker specifies **36 physical DoF**. Zero viewer joints is not zero hardware DoF.
- Folding dynamics and finger coupling are unvalidated; no fabricated coupling.
- Unscaled folded envelope: approximately **827 × 720 × 1554 mm**.
- Maker height: **2200 mm**. Analytic upright estimate: **2242 mm**, not a
  collision-validated pose or an exact dimensional match.
- Source inertial sum: 205.6 kg versus listed 245 kg; completeness unverified.
- Arm-length endpoints and independent maker wheelbase measurement remain unresolved.

## Licence hold

`LICENSE` preserves the full root MIT grant and original package XML declarations
(`BSD-3` at kuavo_assets, `BSD` at both model packages), without synthesizing
BSD terms or copyright. `LicenseRef-Leju-MIT-BSD-Unresolved` intentionally has
`review` status under the unchanged policy. Precise BSD terms and camera/hand
upstream geometry notice scope remain unresolved.

This local candidate is **not approved for publication or redistribution**.
The build's licence check blocks approval; its height-vs-spec warning remains visible.

Evidence: `review/leju-kuavo-5-w/sources/` contains the live DB snapshot, complete
maker manual HTML and article text, original maker images, source/notice
verification and hashes. Independent reviews have not been run for this build.

---
Specs, photos and sources of the robot: [Leju KUAVO 5-W on Global Robot Index](https://globalrobotindex.com/en/robots/leju-kuavo-5-w).
