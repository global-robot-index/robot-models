# Additional EL05 output-face camera evidence

Production-side capture note, **not a completeness verdict**. Prepared for the
parent's next independent visual review; no review has been run by this task.

## Images in this packet

- `renders/closeup-output-bottom.png`: orthographic camera below the model,
  yaw 0°, pitch −90°, looking along +Y toward the output face.
- `renders/closeup-output-oblique.png`: orthographic underside oblique camera,
  yaw −50°, pitch −60°. This makes the projecting pins and mounting recesses
  easier to distinguish than the low-contrast straight-on view.
- `sheet.png`: existing assembled views, both additional views and the complete
  maker cover/dimension-page references. Full-size images remain available.
- `output-face-provenance.json`: camera matrices, exact GLB hash/version,
  decoded geometry hash, renderer/decoder/recipe hashes and image hashes.

The input is the **actual delivered compressed GLB**, SHA256
`c36d869efa3e3ff13dd7954b8175c641ad1af0b7364adfd54e28e7421a3141c5`,
version `1508caa23c80`. It is decoded using the same `scripts/model-check.ts`
and `evidence.load_dump` path used for standard evidence packets.
No alternative CAD/STL, model rotation, repositioning, rescale, repair, component
selection, clipping plane, exploded offset or geometry edit is used.
Only the camera projection changes; the full delivered mesh is retained.

## Existing supported mechanism

Standard `evidence.VIEWS` has no bottom view and the catalog has no custom-camera
field. The candidate-only recipe calls the existing `_save` camera renderer and
`sheet` assembler. It follows `refresh_refs`' existing `closeup-*.png` discovery
and ordering, so reference refresh retains these views in the sheet. No general
renderer, catalog, viewer runtime, gate or policy modification was needed.

Reproduce from `/Users/julieng/Projects/GRI/worktrees/models-coverage-batch`:

```sh
GRI_WEBSITE=/Users/julieng/Projects/GRI/worktrees/models-robinw-notice-reconcile \
  /Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python \
  -m ops.render_el05_output
```

Run as a background job. The recipe decodes into OpenCode scratch, leaving the
parent's prior viewer-check/dump intact. It backs up the preceding sheet in
OpenCode scratch and checks that GLB, manifest, facts, refs and existing review
records remain byte-identical. A full `packets --force` regeneration makes the
standard sheet again; run this recipe **after** it to restore these extra views.

Two independent executions produced byte-identical decoded-geometry hashes,
both images, the sheet and provenance JSON. Packet-render validation passed;
the existing packet-completeness test suite passed all 11 tests.

## Visual inspection and remaining limits

The actual captures were opened. The output face is unobstructed: the annular
flange, eight outer mounting openings, six inner openings, three projecting pins
and central recess/opening can be inspected in the two views. Compare against
the original full maker manual PDF page 9 (`refs/02-maker.jpg`), with the labelled
manual cover (`refs/01-maker.jpg`) as identity context. Original PDF and extracted
page remain in `sources/original/`.

No definite new shape mismatch was identified during this production check.
The uniform-grey surface differs from the maker cover's metallic/dark finish,
as already disclosed. Hole/thread depths and exact fine-surface equivalence are
not established by these renders. Low contrast in the straight-on image and
fine raster speckling along shallow concentric rings should be judged using the
oblique view as well. **Completeness remains for independent review.**

Version and evidence basis remain `1508caa23c80` / `0c34449e1795`. The evidence
pass is unchanged; a fresh visual review must inspect the new views. Existing
uncertain visual records are preserved, not replaced or represented as passes.
