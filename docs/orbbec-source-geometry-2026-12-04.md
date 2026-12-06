# Orbbec source geometry findings

Source: OrbbecSDK_ROS2 `ffba347cadc96d0457a91af59fc06cdf86052728`.
These are source diagnostics, not publication approval.

## Gemini 335 / 336

`orbbec_description/urdf/gemini_335_336.urdf.xacro` lines 75–87
assign `xyz="-25 0 0"` to the left-IR visual; its collision origin is zero.
Independent STL decoding confirms a roughly 8.95 × 10.163 × 10.163 mm
lens. The importer preserves the source correctly.

Left-IR, right-IR and depth meshes are byte-identical (SHA-256
`659f7941809e3168d2eb28be55162d21da74ff9b33803963b3053b7d42b2842b`).
The declared optical rotation makes all 3,679 unique optical vertices
coincide with the left-IR vertices at 10^-8 m rounding. The left-IR joint
is identity relative to depth and its optical child has zero translation.
This supports investigating a narrowly derived zero-origin correction;
it does **not** prove a millimetre/metre error or justify dividing by 1,000.

Five inspected branches, four file-history revisions and the official ROS1
alternative retain the defect. Commit
`b6b5532623d2aa0c78e05470f5374d83dc54c129` changes housing collision origin,
not this visual. No verified official correction was found within that scope.
Both candidates remain held; 336's separate 30/30.7 mm depth mismatch also
remains unresolved. No source transforms or mesh bytes were changed.

## Gemini 335Le / 335Lg

Independent comparison confirms Le's 62,962 unique base triangles also
occur in `camera_bottom_screw_frame.STL` at the same assembled placement.
This is duplicate housing geometry, not just overlapping bounding boxes.
The IMU-named mesh contains physical-looking housing; its name is not
evidence that it can be removed.

Planar triangles accompanying real lens solids may represent windows or
export artifacts. Thinness alone does not establish nonphysical markers,
nor does duplicate geometry alone establish an objectionable exterior.
Lg similarly contains solid IMU geometry with four open triangles.
All source components remain intact for visual review.

Detailed measurements and original pinned files are retained under
`review/orbbec-gemini-*/sources/` in the task working copy.

## Independent visual-failure diagnosis — 6 December

Both 335Le and 335Lg remain held. Direct binary-STL decoding and independent
URDF transforms reproduce the importer's triangles (186,734 Le triangles,
maximum difference 0.466 nm; 172,867 Lg triangles, maximum 3.73 nm).
No triangles are missing. These two sources do not contain COLLADA.

An independent unsimplified CPU depth renderer reproduces the irregular
central opening directly from the original source, including base-only
renders. Scratch removal of exact coincident triangles leaves front depth
bit-for-bit unchanged. Deduplication therefore does not repair the exterior.
Coincident faces may carry different colours or winding, so it is not
automatically appearance-lossless either.

No supported exterior repair was established. Do not fill the opening, move
optics, or remove IMU/planar components without authoritative evidence. These
findings apply to Le/Lg, not automatically to the other variants.

Scratch report: `orbbec_independent/report.json` in the OpenCode temp folder,
SHA-256 `3d7caddab6eaf492be328628da6117f79860e9ac8db4335995e3d617f833e8c8`.
Original Lg base SHA-256:
`d4f634468727236e3b6e7cea7b2fbeae65c4a86e10657c35a00ad9fe8f839ead`.
Original Le base SHA-256:
`785f7c6b21b66b43775af717380a8fafae25393ed6a7a973bcdf773be904974c`.
