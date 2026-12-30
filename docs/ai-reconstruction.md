# AI segmentation and reconstruction (investigation + benchmark plan)

**31 Dec 2026:** Local single-photo trials ran on Apple Silicon with TripoSR,
Step1X-3D and TRELLIS.2. Nine engineering references and two service products
were inspected. TRELLIS.2 beat TripoSR on eight of nine aligned surface
F-scores at 2% of the bounding-box diagonal, but sometimes generated a floor
or distorted structure. This is a shape comparison, not dimensional accuracy.
No paid compute. DINOv3 access approved; use independent cut-outs, not RMBG-2.0.

## When AI is allowed at all

Only for robots with **no** engineering model (no URDF/MJCF/CAD), to produce a Level 1
(reconstructed exterior) or Level 2 (segmented exterior) asset. AI output never becomes
Level 3–4, never shows internals, never drives joints, and is always labelled
"illustrative" with `provenance.ai = {used: true, tool, version, inputs}`.

For a `photo-illustration`, keep the files and review packet private. Record the
maker page, input hash, generator revision, GLB, preview, original reference,
eight-view sheet and actual viewer check. `height_m` and `size_m` only frame
the camera: `unitless` excludes physical comparisons. No line-up front image,
download, part data, or joint controls. Use `review.illustration.review` for
separate visual and evidence sessions on the exact version. Both must pass;
an editorial approval names that version. Reject uncertain identity, missing
major features, extra props, misleading hidden sides, restricted sources and
maker holds. A general approval to try this workflow is not a model review.
Publish through the normal staged release, smoke and maker-review pipeline.

## Candidates

| Tool | What it does | Licence (to re-check before use) | Runs on |
|---|---|---|---|
| Hunyuan3D-2.x + Hunyuan3D-Part (P3-SAM, X-Part) | image -> mesh; mesh -> parts (P3-SAM segmentation, X-Part part generation) | Tencent Hunyuan community licence (territory and user-count limits; excludes EU/UK/KR in some versions) | local GPU ≥ 24 GB |
| PartCrafter | image -> mesh already split into parts | MIT-style research code; weights terms to check | local GPU |
| NVIDIA PartField | feature field -> hierarchical part segmentation of an existing mesh | NVIDIA source code licence (non-commercial for some releases) | local GPU |
| SAMPart3D / SAMesh | zero-shot mesh part segmentation | research licences | local GPU |
| Tripo API | image -> textured mesh, part segmentation endpoint | commercial API, per-call cost | cloud (paid) |

Licences of the model weights matter more than of the code; several are non-commercial or
territory-limited, which would block them for GRI (a commercial site).

## Apple Silicon check (29 Nov 2026, zero-spend policy: no GPU rental, no paid API)

Workstation: M5 Max, 18-core CPU, 40-core GPU, 128 GB unified memory, macOS 27.2.1.

| Tool | Runs on this Mac? | Blocker |
|---|---|---|
| TRELLIS.2 + PR #175 (MPS/Metal) | yes (PR author: M4 Max 36 GB, 1005 s per image at 512 px, 17.8 GB peak RAM, 3.1 M triangles; code MIT) | needs DINOv3 (Meta, gated on Hugging Face: account + accepting its terms); RMBG-2.0 (gated, weights non-commercial) is skipped when we feed our own RGBA cut-outs; Metal extensions are pinned forks; PR not merged |
| stable-fast-3d-mlx (MLX port of Stability SF3D) | yes (~12 s per image reported) | weights gated on Hugging Face (Stability AI Community Licence: free under USD 1 M annual revenue, "Powered by Stability AI" attribution) |
| Hunyuan3D-2.1 (MLX port / MPS port) | yes (~25-30 GB) | Tencent Hunyuan Community Licence excludes the EU, UK and South Korea and needs a separate licence above 1 M monthly users |
| Hunyuan3D-Part (P3-SAM, X-Part) | no (CUDA 12 kernels) | unsupported on Apple Silicon |
| PartCrafter | no (CUDA, ≥ 8 GB NVIDIA) | unsupported on Apple Silicon |
| NVIDIA PartField | no (CUDA) | NVIDIA non-commercial licence: blocked for GRI anyway |
| Tripo API | cloud | paid: not authorised |

Result: nothing has been generated. Every locally runnable candidate needs either a Hugging
Face account that accepts the model's licence terms (TRELLIS.2 via DINOv3, SF3D) or a licence
with a territory restriction (Hunyuan). Accepting licence terms for the company is an owner
decision, so the benchmark below is ready but not run. All 94 current packages are converted
engineering descriptions, so no listing is waiting on AI geometry today.

## Proposed multi-view segmentation benchmark (not run)

- **Ground truth set**: 12 robots that already have Level 3 packages (G1, H1, Go2, Spot,
  UR5e, Franka FR3, xArm 7, Shadow Hand, Ability Hand, Booster T1, Stretch 3, TIAGo). Render 4
  product-style photos from the GLB (CPU renderer) as the AI input.
- **Reconstruction metrics**: Chamfer distance and F-score @1 cm/2 cm after scale + ICP
  alignment against the engineering mesh; silhouette IoU from 8 views; height error vs spec.
- **Segmentation metrics**: part-level mIoU against the package's component groups (head,
  torso, arm, leg, hand…) after label matching; boundary precision; number of spurious parts.
- **Cost/time**: seconds per robot, GPU memory, API cost per robot.
- **Pass bar for Level 2**: F-score @2 cm ≥ 0.7, part mIoU ≥ 0.6, no part crossing a real joint
  boundary, human review of every asset.
- Output: `registry/ai-benchmark.json` + a contact sheet; decision per tool (use / do not use).

GPU rental and the Tripo API are not authorised (zero-spend policy, 29 Nov 2026).
