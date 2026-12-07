# Local reviewer shadow-validation design — NOT ENABLED

This is a proposal only. No local inference, benchmark, reviewer registration,
publication approval, configuration change or gate change was performed.
Historical model decisions are reference labels, not automatically human gold.

## Observed local resources

`~/Models/bin/local-check local-explorer` selected `local-explorer` /
`qwen3.8:27b`; `local-check local-reader` selected `local-reader` /
`qwen3.6:35b-mlx`. No delegation tool was discoverable in this session.
Ollama `/api/show` advertised **vision** for these installed models:

- `qwen3-vl:8b-instruct` — 6.2 GB, Q4_K_M
- `qwen3.8:27b` — 17.5 GB, Q4_K_M
- `qwen3.6:35b-mlx` — 23.1 GB, nvfp4
- `qwen4:35b-a3b-nvfp4` — 35.9 GB, nvfp4
- `qwen4-trial:35b-32k` — 35.9 GB, nvfp4
- `nemotron-3.5-super:latest` — 79.6 GB, nvfp4

Capability advertisements are not evidence of successful image ingestion.
Model tags are not authoritative parameter counts: backend metadata differs
for some tags. Exact digests, backend details and capabilities are saved in
`OpenCode temp/gri-local-search-shadow-20261207/ollama-models.json`.
Ollama reported no loaded models during inspection; none were loaded here.
For an authorized future pilot, use the 8B model first, then the local-check
selected reader if capacity permits; one large local workload at a time.
Do not load the 79.6 GB model merely because it is installed.

## Historical inventory

998 review records across 270 packet directories:

| Role | Pass | Fail | Uncertain | Invalid/error |
|---|---:|---:|---:|---:|
| visual | 372 | 69 | 73 | 3 |
| evidence | 377 | 17 | 33 | 15 |
| config_visual | 12 | 5 | 2 | 0 |
| config_truth | 12 | 5 | 3 | 0 |

Full file lists grouped by verdict:
`OpenCode temp/gri-local-search-shadow-20261207/review-files-by-decision.json`
(SHA256 `b9740bad46c2d4472b50a5601121bc5261fd42436696cc3b6cc82f810a013835`).
The richer `review-packet-inventory.json` records each path, original review
hash, role, model, version, evidence basis, errors and current-packet screening
(SHA256 `b8aadeb93c0b541d875cddf2e3745fb3552c17c11bdc674f056e827a43b5dab1`).

Examples, not a replacement for the full list:

- Pass: `review/hebi-robotics-r-series-actuator/reviews/{visual,evidence}-1.json`;
  `review/abb-irb-2600/reviews/{visual,evidence}-1.json`.
- Fail: `review/1x-eve/reviews/visual-1.json`;
  `review/orbbec-gemini-2/reviews/visual-2.json`;
  `review/epson-gx8/reviews/evidence-1.json`.
- Uncertain: `review/1x-eve/reviews/evidence-1.json`;
  `review/clearpath-robotics-dingo/reviews/visual-2.json`.

Only 52 visual records (36 pass/9 fail/7 uncertain) and 48 evidence records
(39 pass/1 fail/8 uncertain) match current facts version+basis and have local
render/reference files. This checks presence, not immutable historical-image
identity or full packet completeness. Multiple decisions on one packet are
not independent samples. Configuration reviews must be evaluated separately.

## Proposed protocol

1. **Freeze and reconstruct evidence.** Bind every case to source pin, GLB,
   manifest, facts, reference originals, rendered views and review hashes.
   Restore the exact historical snapshot before using old failures. Never pair
   a failed old review with a subsequently corrected current image.
   Exclude invalid/error-only runs from gold labels. Count missing snapshots
   separately; do not quietly drop hard negatives to improve results.
2. **Adjudicate gold.** A human/domain reviewer resolves contradictory historical
   decisions, distinguishes accepted minor omissions from critical defects and
   confirms rights/variant evidence. Retain pass/fail/uncertain and per-criterion
   labels. Unresolved rights or identity is a non-pass, not an inferred pass.
3. **Prevent leakage.** Group by source family/manufacturer and geometry lineage;
   keep all retries, variants and revisions of a family in the same split.
   Use separate calibration/development and frozen held-out groups. Blind the
   model to verdict files, prior summaries, approval counts and published state.
   Human scoring is blinded to model identity.
4. **Separate visual and evidence tasks.** Use the existing rubrics unchanged.
   Visual input gets exact renders, references and disclosed limitations;
   evidence input gets full licence/provenance/spec/source records. Missing
   information must produce uncertainty. Never infer commercial rights from
   appearance, repository popularity or an SPDX badge alone.
5. **Shadow execution only.** An authorized future isolated runner would write to
   a separate scratch `shadow/` directory, never `review/*/reviews`.
   Provide read-only evidence, no production credentials, DB writes,
   publication tools, network discovery or gate APIs. Fix digest, prompt,
   context/image resolution and seed/temperature; record image-ingestion tests,
   token limits, latency, peak memory, failures and raw predictions.
6. **Score independently.** Report per-role and per-defect confusion matrices,
   pass-on-fail and pass-on-uncertain rates, abstention, citation correctness,
   known-good coverage, family-level confidence bounds, and three-run stability.
   Run rights/variant traps and missing-reference cases as separate challenge
   sets; do not inflate independent-case counts with synthetic duplicates.

## Proposed acceptance thresholds (evaluation milestones, not authority)

- Zero false passes on critical identity, missing geometry, unsupported motion,
  asset-rights and prohibited-use cases in the held-out set.
- Per role, zero false passes among at least **299 independent adjudicated
  non-pass cases**, giving a one-sided 95% binomial upper bound below 1%
  (`1 - 0.05**(1/n)`). Cluster dependence must reduce effective sample size or
  use a conservative family-level interval. Current records cannot establish
  this threshold, especially evidence negatives.
- At least 95% balanced three-class accuracy, 90% correct pass coverage on gold
  positives, 100% supported citations for critical rights/identity assertions,
  and at least 95% supported citations overall.
- At least 95% label agreement over three identical-input runs; zero critical
  non-pass-to-pass flips. All malformed, truncated or missing-input runs
  abstain and count against operational reliability.
- Report results even when thresholds fail; no tuned holdout or silent reruns.
  Insufficient cases means **not validated**, not a relaxed threshold.

Even meeting every threshold authorizes only continued shadow evaluation and
a separately reviewed proposal. It does not enable a local model to approve
publication. Existing independent review/publication gates remain unchanged.
