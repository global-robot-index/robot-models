# Independently supplied source-inspection evidence — integration

7 December 2026. Evidence, **not review approval**. Original verifier artifacts
below were copied byte-for-byte from the user-supplied
`OpenCode temp/rs00-independent-20261207/` directory. The integrator did not
rewrite the report, script, results, assembly traversal, pinned README or image.
This addresses inability to inspect binary STEP in the earlier review; it does
not retroactively change that review or establish a confirmed geometry defect.

## Access from the reviewer sandbox

The existing catalog `claims` mechanism populates
`facts.json → asset.claims_to_verify` with packet-relative paths:

- `source-proof/REPORT.md` — verifier's report and limitations.
- `source-proof/verify_source.py` — unmodified independent inspection script.
- `source-proof/verification.json` — numeric comparison results.
- `source-proof/assembly.json` — source assembly traversal.
- `source-proof/README.pinned.md` — independently downloaded maker README;
  lines 125 and 134 identify RS00 and L1.
- `source-proof/source-views.png` — source-derived image readable with `read`.

`reviewers.sandbox()` copies these regular files with the packet; no external
symlink, scratch-directory permission or binary STEP reader is needed to inspect
the report, results, code, text or image. This uses existing supported claims and
packet-copy mechanisms, not a new facts schema, reviewer instruction or gate rule.

The source image is **verifier-generated from the supplier STEP**, not an official
photograph and not a prepared-STL/GLB render. It is deliberately absent from
`refs.json`'s maker-photo list. Existing official references remain unchanged.
Its axes/triangle shading are diagnostic; it is not a photographic surface claim.

## Integrity inventory (SHA256)

| File | SHA256 |
|---|---|
| REPORT.md | `7608925867da12f14ef0ef563b1dfabb19bf8e933cf8a78dd083621e07c11d09` |
| verify_source.py | `210cb938d86cc195d47b85d69a36bbf589d364a37d3cdaeda9270743424da43f` |
| verification.json | `7af6a0b5beab27a9260d8405114263f0eb93b4cce5a2f5b86d448167319f569b` |
| assembly.json | `80bf58126c7f5806aac814e42e8c9feb9fb1a3fa88af3df03741f2c5b9743e97` |
| README.pinned.md | `49594145e53a4fad74b20fc23a94a123d03405aa85474dc5b08e2c70c09e2e90` |
| source-views.png | `a906b86ad9204abe3a6efca061bc30bc9e91ea285b898b3c1f5ec206445e5e2d` |
| LICENSE (supplier MIT) | `28b230c6ce4c5b518321781b9e673b71badea6552f5e90c588126d28bf897994` |

Supplier pin: RobStride/EDULITE_A3 at
`088b166cf08ec110c1d6c3af42f0a73468b847cb`.
[STEP payload](https://media.githubusercontent.com/media/RobStride/EDULITE_A3/088b166cf08ec110c1d6c3af42f0a73468b847cb/hardware/step/Edulite_A3.step):
28,837,491 bytes; SHA256
`1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972`.
[Pinned README](https://raw.githubusercontent.com/RobStride/EDULITE_A3/088b166cf08ec110c1d6c3af42f0a73468b847cb/README.md).
Supplier geometry, derived views and README retain the adjacent supplier MIT
notice. This does not assign supplier authorship to the verifier's code/report.

## Findings and limits

The report establishes exact float32 triangle-multiset correspondence for the
selected whole RS00-L1: 179,278 triangles including 32 degenerates, zero missing
or extra, duplicate multiplicity retained. It ignores winding/order and does not
assess STL normals, GLB compression/transforms, exact retail revision, full
internals, manufacturing fit or maker drawing. Revision remains unmarked.
The script and report state that production preparation Python was not read or
executed; preparation JSON supplied claimed target/meshing parameters only.

The original report/script retain original absolute reproduction paths as
historical evidence. For reproduction in a fresh scratch directory, copy
`verify_source.py` and the hash-verified supplier `Edulite_A3.step` together.
The unmodified script's `PREP` points to this worktree's existing prepared STL.
Run only in the isolated OCP environment; outputs overwrite files beside the
script, so do not run it over this preserved evidence directory. Integration did
not rerun or modify verifier outputs.

The independently downloaded STEP and original `source_triangles_mm.npy` are
also retained locally under `sources/independent/` in this packet (ignored heavy
artifacts); the durable report/script/results/image/README are tracked here.
Source URL, pin and hashes allow retrieval without the original temp directory.
