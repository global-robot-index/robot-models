# Independent RS00 source verification

Downloaded supplier STEP directly from media.githubusercontent.com/media/RobStride/EDULITE_A3/088b166cf08ec110c1d6c3af42f0a73468b847cb/hardware/step/Edulite_A3.step. Raw GitHub URL returned an LFS pointer declaring the same SHA256 and 28,837,491 bytes.

STEP SHA256: `1a24c540e9e21a51c3f5e89fa2203010b9b942d7ed791a98eba6c2e06befc972`

Compared prepared STL: `/Users/julieng/Projects/GRI/worktrees/models-coverage-batch/review/robstride-00/sources/prepared/rs00.stl`

STL SHA256: `7b5d1fdbc2bbb8e2709d4017f5ed139df9ee912f67817c5a1e69c69fb14bdd38`

Independent XCAF traversal found 44 free roots and exactly one named RS00-L1, alongside separate RS00-L2 and RS00-L3 roots. Selected whole RS00-L1 directly by XCAF name, without production selector/fingerprint/code. Topology: 1 solid, 6 shells, 297 faces; 1,628 edge occurrences and 3,256 vertex occurrences (not deduplicated counts). Shape and every face placement are identity. Bounds mm: (-27.857142957, -28.500000100, -51.000000100) to (29.142857243, 28.500000100, 1.000000100); nominal extent 57×57×52. Volume 127845.07260276127 mm³.

Independently tessellated every face at claimed absolute deflection 0.02 mm and angular deflection 0.1 rad, non-relative, serial, installed OCP 8.0.1.1. Converted mm to metres and float32 only. Exact triangle-multiset comparison (ignoring winding/order, retaining duplicate multiplicity): 179,278 triangles on each side, ZERO missing and ZERO extra. Includes 32 float32 zero-area triangles. Therefore no geometry addition or exclusion within selected RS00-L1 is evidenced; other STEP roots intentionally are not part of this single-actuator selection. This compares geometry, not STL normals/winding.

Product mapping is separate: independently downloaded pinned README explicitly says “Robstride RS00 ×3 (L1-L3)” (line 125) and maps L1 to RS00 (line 134). README SHA256: `49594145e53a4fad74b20fc23a94a123d03405aa85474dc5b08e2c70c09e2e90`. This is manufacturer repository evidence of identity, not proof of exact production revision, manufacturing fit, complete internals or current retail equivalence. No maker drawing was independently checked. GLB compression/transform equivalence is outside this STL comparison.

Artifacts: `assembly.json`, `verification.json`, `source_triangles_mm.npy`, `source-views.png` (four source-only views), `README.pinned.md`, and independent `verify_source.py`. Production preparation JSON was read only as claimed target/meshing parameters; production Python was not read or executed.

Reproduce with:

```
/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode/gri-cad-inspect-venv/bin/python /private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode/rs00-independent-20261207/verify_source.py
```

Script SHA256: `210cb938d86cc195d47b85d69a36bbf589d364a37d3cdaeda9270743424da43f`

Image SHA256: `a906b86ad9204abe3a6efca061bc30bc9e91ea285b898b3c1f5ec206445e5e2d`

Evidence only, not approval. No project files changed.
