# EduLite 05 — isolated STEP preparation

Production candidate only, 7 December 2026. Existing listing `robstride-edulite-05`
(EduLite 05, Robstride, actuator). Baseline remains 219 live / 2,142 listings.
Independent review belongs to the parent workflow; this task supplies no review approval.

## Source and identity

- Supplier: <https://github.com/RobStride/EDULITE_A3/tree/088b166cf08ec110c1d6c3af42f0a73468b847cb>.
- File: `hardware/step/Edulite_A3.step`, 28,837,491 bytes.
- SHA256: `1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972`.
- Payload: <https://media.githubusercontent.com/media/RobStride/EDULITE_A3/088b166cf08ec110c1d6c3af42f0a73468b847cb/hardware/step/Edulite_A3.step>.
- Licence: full root MIT, Copyright (c) 2026 RobStride; SHA256
  `28b230c6ce4c5b518321781b9e673b71badea6552f5e90c588126d28bf897994`.
- Select exactly one XCAF free shape named `EL05_L5`, and require geometry fingerprint
  `09e3d11f0c6f58170a7d4509fcb4b3f10c04ab84e554d43e49512fe05ade306c`.
  This hashes sorted rounded vertices, sorted face areas/centroids, counts and volume.
  Enumeration order is irrelevant; OCCT version and original placement are part of
  this bounded identity check. It is not a universal BREP equivalence algorithm.
- Require valid topology, one solid, six shells, all 647 faces, volume
  29055.016191 mm³, original bounds approximately
  `[-76.2,-23,169]..[-30.2,23,216]` mm. No cutting, repair, welding or part removal.

The arm URDF's 106-mm `el05_l6.stl` is **not** the source. The complete A3 arm has
no corresponding existing listing. Product selection is from supplier CAD boundaries.

## Conversion and closure

`ops/prepare_el05.py` has no dependency on temporary helper code. OCP is imported
only during preparation and is absent from toolkit runtime requirements.
Use CPython 3.12.16 and the isolated `ops/el05-requirements.txt` environment.
The already installed scratch environment is sufficient; no global install is needed.

```sh
# Set OCP_PY to the isolated environment's bin/python; INPUT to verified downloads.
"$OCP_PY" ops/prepare_el05.py \
  --step "$INPUT/a3-CAD.step" --license "$INPUT/edulite-LICENSE" \
  --output "$NEW_EMPTY_OUTPUT"
```

STEP declares metres; set OCCT system units explicitly to millimetres. Apply each
face triangulation location once, preserve original world coordinates, and multiply
coordinates by 0.001 once for metre STL. Shape location is identity; original
assembly placement is already encoded in geometry. URDF visual origin and scale
remain identity. The later standard GLB build rotates/centres/grounds for display.

Absolute deflection 0.02 mm, angular tolerance 0.1 rad, relative mode false, parallel
meshing false. Retain every tessellated face and all triangles, including **four
zero-area triangles**. Canonical cyclic ordering preserves winding; sorted triangles
make stable binary STL. Float32 STL degeneracy is measured separately.

The fixed STL hash is
`c2d2a37c013ef1a31e9230d15a4e521da75dba21dd31c12101988a0f9a1e3839`;
205,508 triangles, extent approximately 46 × 45.994498 × 47.000006 mm.
All six original CAD bounds match within 0.025 mm (observed maximum 0.002752 mm).
The fingerprint is recomputed after meshing to check unchanged BREP geometry.

Outputs: `el05.urdf` → only `el05.stl`, full supplier `LICENSE`, and
`preparation.json` (supplier repo/pin/file/hash, selector, placement, units, converter
file/hash/versions and output hashes). No material/texture dependencies.
The GRI URDF/preparation code is Apache-2.0; the geometry remains RobStride MIT.
The candidate uses a **real Git-pinned URDF path**, not an expanded empty-file wrapper.
Its top-level provenance identifies GRI's preparation repository and actual file.
Supplier STEP provenance is retained in the adjacent preparation manifest and
catalog claims, explicitly distinguished from the prepared URDF author.

## Reproducibility and rejection tests

```sh
# Each test output must be a new folder; neither invocation overwrites existing work.
"$OCP_PY" ops/prepare_el05.py --step "$INPUT/a3-CAD.step" \
  --license "$INPUT/edulite-LICENSE" --output "$NEW_TEST_OUTPUT" --test
EL05_INPUT="$INPUT" EL05_PYTHON="$OCP_PY" \
  /Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python \
  -m pytest -q tests/test_el05_preparation.py
```

The integration test runs two separate processes and compares all output bytes;
offline tests reject wrong hashes, missing/ambiguous names, wrong units, moved
geometry, truncation and nonfinite coordinates. Integration also rejects changed
URDF scale and external mesh references even with altered manifest hashes.

## Evidence and limitations

Maker comparison source: `RobStride/Product_Information` at
`9dcbce6df00bfe5a887fd6839ec1f64b2a230778`,
`Product Literature/CAN2.0/EL05/EL05User Manual260713.pdf`, page 9
(Ø46, 44-mm housing plus 3-mm extension), and sibling `el05.stp`.
Keep the full manual, unaltered extracted page and original source files locally
in `review/robstride-edulite-05/sources/original/`; the evidence inventory records
their exact hashes and pinned download URLs. Reference CAD is comparison-only:
the A3 MIT grant does not extend to Product_Information.

This is a supplier-simplified static exterior, hardware revision unmarked. The
detailed maker reference has 18 solids / 1,036 faces. Rigid alignment matched
93.2056% of source vertices within 0.02 mm (reverse 59.84296%); this is **not**
exact surface equivalence or evidence of every internal part/fastener.
Appearance is uniform grey, no labels/textures, inferred physics or shaft motion.
Orbit only; no explode, internals or animation.

## Standard build and hold policy

After committing the prepared source closure, pin that commit in the catalog.
Build using the original toolkit venv, not the OCP venv:

```sh
/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python \
  -m gri_models.build '=robstride-edulite-05' --no-render
```

The standard exporter welds vertices and fixes winding/normals, then calls
gltfpack `-cc -kn -noq -si 1.000` (205,508 is below the 220,000 budget).
This is downstream display processing, not intact STEP preparation. Record actual
raw/exported counts and bounds separately; gltfpack can drop degenerate or
redundant triangles even at ratio 1. Manifest face counts are input estimates.
No importer, exporter, gate or runtime exceptions are permitted here.
Any technical failure remains a hold; successful preparation/build is not
independent review or publication approval. See the candidate build report for
observed processing, exact model hash and unresolved holds.
