# Independent review and publication

The model that produces a package never approves it. Routine packages go live without the
owner; the owner only sees exceptions (licence questions, quarantined packages, spending).

## Workflow

| # | Stage | Code | Who |
|---|---|---|---|
| 01 | Discovery (official repos, upstream changes) | `sources/inventory.py`, `monitor.py` | production agent; monitor files `discover` jobs |
| 02 | Production (import, normalise, parts, explode, GLB) | `build.py` | production agent / local worker |
| 03 | Technical validation | `processing/validate.py`, website `scripts/model-check.ts` (website checkout at `$GRI_WEBSITE`, default `~/Projects/GRI/site`) | deterministic |
| 04 | Independent review (visual + evidence) | `review/reviewers.py` | separate sessions, other model family |
| 05 | Correction loop | `review/run.py decide` | production agent fixes, reviewers re-check the new version |
| 06 | Publication | `review/run.py decide --publish` -> `/api/models/publish` | publication service, canary first |
| 07 | Manufacturer invitation | website `src/lib/outreach.ts`, cron `/api/cron/outreach` | only after the owner switches outreach on |
| 08 | Manufacturer feedback | `/api/maker` portal -> `maker_feedback` | triaged, verified, re-reviewed like any change |

## Evidence packet (`review/<key>/`)

Built by `python -m gri_models.review.run packets` from the package alone:

- `renders/` — front, rear, left, right, two perspectives, exploded front and perspective,
  part-colour map with legend, close-ups of hands/grippers/head/feet (800 px, CPU z-buffer
  rasteriser, same camera and light for every robot), `sheet.png` contact sheet (1600 px).
- `refs/` + `refs.json` — reference images downloaded by the pipeline (reviewers cannot see
  images through web fetch): the GRI listing photo, product images from the maker's own
  pages (site-wide banners dropped; a warning when the page address names another model),
  one Wikimedia Commons photo, and the render shipped upstream with the source file
  (checks conversion, not identity).
- `viewer-check.json` — the website viewer code run headless on the GLB: loads, node ids,
  finite geometry, scale vs manifest, grounded, duplicates, face/draw-call/memory budgets,
  selection, rest pose = original, explode separates / stays in frame / is reversible,
  joint poses valid / in frame / reversible.
- `facts.json` — GRI listing (name, maker, category, specs with sources), the asset (source
  repository, commit, file, names inside the file, import notes), licence file excerpt,
  measured height / footprint / reach / joint count, the fidelity and modes the site would
  enable.

The packet holds no opinion of the production agent. Two fields carry production-side
statements on purpose, clearly marked: `asset.claims_to_verify` (file + value or page + quote
that the reviewer must open itself; unconfirmed claims count for nothing) and, for configurator
assemblies, `asset.configurator_assembly` (the editions or options the assembly is shown for,
with the maker's wording from the configuration file). An assembly such as the DR02 Pro body is
judged against that edition, not against the listing's default-edition specs.

When part of the geometry comes from another repository (for example Robotiq gripper meshes on
a Kinova Gen3 arm), `asset.geometry_from_other_repositories` names that repository, its pinned
commit and its licence notices; the package LICENSE carries those notices after the main one,
and the evidence reviewer checks that licence too.

Reference images may also come from a maker's PDF (a datasheet or brochure page): the collector
takes the embedded product photo and records `<pdf>#page=N&image=M` as its address. For
configurator reviews, sources marked `document: true` in the configuration file are downloaded,
cut to the listed pages and placed in the packet (`sources/<key>.pdf` + extracted text, with the
download's SHA-256), because the reviewers' fetch tool cannot read PDFs. The model evidence
packet does the same when `configurator_assembly` quotes such a document, so the evidence
reviewer reads the same pages. A listing's main model that stands for one edition (an
`edition:` option, e.g. the 7-DoF Kinova Gen3) also gets `configurator_assembly`, noting that
the listing's specs may cover several editions.

## Reviewers

| Role | Looks at | Model (existing subscriptions only) |
|---|---|---|
| Visual (agent B) | renders, references, viewer check | `openai/gpt-6.1-terra` (ChatGPT subscription) |
| Evidence (agent C) | facts, source repository, licence, maker pages (web fetch) | local `ollama/qwen3.6:35b-mlx` (different model family from both production and the visual reviewer); GPT in a separate session when the local model is unavailable or as second opinion. Each record names its model, so the review history shows which packages had a second model family |
| Configuration truth / visual | editions, options, rules, quotes vs the maker page; each reachable selection with its 3D assembly and caption | GPT (two separate sessions); local Qwen when the GPU is free |

Production runs on Claude; `gates.py` refuses reviews from the Claude/Anthropic family.
Each review is a fresh `opencode run --agent reviewer` session in the packet folder with
read and web-fetch tools only (no edit, no shell, no delegation). The record keeps model,
session id, seconds, every tool call with its target, and the JSON verdict. A review that
did not actually open the required renders or `facts.json` is marked invalid.
The session works in a throw-away copy of the packet; any tool call outside it marks the
record invalid ("left the sandbox"). One exception: when a fetched page is too long, OpenCode
saves its full text under `~/.local/share/opencode/tool-output/` and names the file; the
reviewer may read or search the files its own fetches produced (the AgiBot X2 page keeps its
specifications in collapsed sections that only appear in that saved text), never other files
of that folder.
`reviewers.PROTOCOL` is bumped when criteria change; older records stop counting.

Verdicts: `pass`, `fail` or `uncertain` per criterion, defects with severity
(critical / major / minor) and fix hints. Agreement between reviewers is supporting
evidence, not proof; a pass/fail conflict between two reviewers blocks gate F.

When only the geometry file changes (for example a colour fix) the visual review must be
redone, but the evidence review still counts if `evidence.evidence_basis(facts)` is the same:
a hash of `facts.json` without `model_version`, `technical_checks` and `reference_images`.
Any change in the GRI listing, specs, source, licence, joint names or measurements changes
the basis and requires a new evidence review.

## Gates (all must pass; a high score never compensates a failed gate)

| Gate | Passes when |
|---|---|
| A Identity | both reviewers confirm maker, model and generation |
| B Licensing | licence policy allows it and the evidence reviewer confirms the licence covers the meshes and permits public modified redistribution |
| C Geometry | build and viewer geometry checks pass; visual proportions, limbs, completeness, attachment, mesh quality, materials pass; no critical/major defect. A criterion marked 'fail' only because of minor cosmetic defects, in a review whose overall verdict is pass, is accepted and the defect is kept in the gate note. Reviewers record a difference from the references as minor when the visitor-facing 'Known limitations' text names it and the source model really has it (e.g. the G1 face visor, LinkerBot thumb bellows, DR02 arm caps); a missing or understated limitation is major |
| D Function | viewer function checks pass; exploded view judged usable |
| E Product truth | variant label and nothing fabricated pass (dimensions/DoF may be uncertain, never fail); no invented internals. For a converted engineering description (fidelity 3-4, no AI geometry) a visual 'uncertain' on internals is settled by provenance when the evidence reviewer found nothing fabricated |
| F Independent review | the visual review is for this exact model version; the evidence review is for this version or for a packet whose evidence (`evidence_basis`: listing, specs, source, licence, names inside the file, measurements) is unchanged; non-Claude family, distinct sessions, no conflict |
| G Performance | budgets met (faces, draw calls, GPU memory, file ≤ 2.5 MB) |
| H Transparency | source, commit, licence, fidelity label present and the package is listed in `/licenses/3d-models.txt` |

Configurations use A, D, E and F (plus their own technical checks: every row sourced with a
verbatim quote, one default edition, every reachable selection has a 3D view or says it is
the closest model, base model reviewed).

## Stages

`discovered`, `awaiting_source`, `processing`, `awaiting_validation`, `awaiting_review`,
`corrections_required`, `licensing_blocked`, `evidence_insufficient`, `ready_to_publish`,
`published`, `manufacturer_review_requested`, `manufacturer_feedback_received`,
`corrections_pending`, `updated`, `withdrawn`. Every transition is a row in `asset_events`
(actor, actor kind, version, gates, reason).

- A failed gate -> `corrections_required`; the defect and its evidence stay in the record.
  After 3 failed versions the package is quarantined (reason starts with `quarantined`) and
  shows under "Needs your decision".
- Open questions (`uncertain`) -> a second reviewer; still open -> `evidence_insufficient`.
- A changed package gets a new version (hash of GLB + metadata) and needs new reviews.

## Publication

- A release is one version of everything the site shows for a package, all immutable and
  named after the version: the GLB `models/<key>--<version>.glb`, its metadata (parts, joints,
  options, limitations, sources, licence), the still image used when WebGL is unavailable
  (`models/previews/<key>--<version>.png`, the reviewed perspective render) and the front image
  for the comparison line-up (`models/fronts/<key>--<version>.png`, rendered on the CPU by
  `review/front.py` with the same camera rules as the site's line-up). The release is recorded
  in `asset_versions` before it can go live. Live rows (`robot_models`, `model_assets`,
  configurator tables) change only through the publication service, which re-checks stage,
  version and gates, is idempotent, and supports withdraw and rollback: a rollback copies the
  previous release's metadata back, so its own preview and front image come back with it.
- `decide --publish` publishes at most `app_settings.autopublish.canary` packages on its first
  run (canary), then the rest. After each publication a smoke test loads the live robot page
  (must reference the new file and show the model section), the GLB (same byte size) and the
  release's preview and front images (HTTP 200); failure rolls back automatically.
- `python -m gri_models.registry` writes `registry/STATUS.md` and `registry/status.json`: one row
  per package from GRI robot to live file (source commit, licence, build version, reviews of that
  version, stage, live version, preview and front present), with totals counted from those rows.
- Publications go out in batches of 8 without touching the page cache; each batch ends with
  one `refresh` call, which marks cached pages stale (served while they rebuild in the
  background, `revalidateTag('index', 'max')`), then smoke tests. Before the first batch and
  90 s after each one the run checks that the home page and a robot page start answering
  (first byte) within 8 s;
  if not, it stops publishing and only records decisions (circuit breaker).
- Why: on 29 Nov 2026 each of 54 publications expired the whole page cache at once
  (`expire: 0`). Every visitor and crawler request then rebuilt all listing data together,
  and the small Supabase instance stopped answering (site and database down for over half
  an hour). A model whose robot listing is not public (status `review`) stays
  `ready_to_publish` instead of failing its smoke test.
- Already-published legacy models stay live until a reviewed version replaces them or a
  critical defect withdraws them.
- A configurator's review covers the exact model versions it shows. When one of those models
  gets a new published version, the configuration's own version changes too.
  `python -m gri_models.review.config recheck [--publish]` rebuilds every configurator packet and
  sends a changed one through both reviewers again. The daily pass runs it at the end of
  `decide --publish`. The live configuration stays on the page meanwhile, and a failed
  re-review shows up as an exception on the admin page.

## Local worker and monitoring

- `python -m gri_models.worker` (launchd agent `ops/com.globalrobotindex.models-worker.plist`,
  `ops/worker.sh install|pause|resume|status`) pulls jobs from Supabase over outbound HTTPS
  (no open port on the Mac), runs build -> evidence -> reviews -> gates with `nice`, bounded
  retries with back-off, pauses on battery, high load, low memory/disk or `~/.gri-worker-pause`,
  and sends heartbeats shown in the admin.
- `python -m gri_models.monitor` (daily via the worker) compares pinned commits with upstream
  HEAD and files a `discover` job per changed repository with the affected packages. A new
  upstream version never replaces a published one without passing review again. It also
  files a `discover` job for every published GRI listing that gained a licence-clean robot
  description in the inventory.
- Once a day the worker also runs one pass over every package: stale evidence packets are
  rebuilt, missing visual and evidence reviews are run (packages already reviewed on their
  current version are skipped), and the gates publish what is ready, including models whose
  GRI listing went public since. One package failing in that pass does not stop the others; it
  is tried again the next day.

## Unattended nightly run

`ops/nightly.py` (launchd agent `com.gri.models.nightly`, daily 03:30, `ops/nightly.sh install|pause|resume|status|dry`)
processes packages that agents have staged (asset_states `awaiting_review` / `ready_to_publish`, built package in the
checkout the agent is installed from). It never discovers or builds. Order: preflight (lock, toolkit current with
origin/main and gate code unmodified, Mac idle, site healthy, database, publication token, reviewer CLI) ->
packets, visual and evidence reviews that are missing for the current version -> licence notice (only through a
fresh site worktree from origin/main, scoped commit, normal push, `vercel deploy --prod`, READY, live file equal to
the committed one) -> `decide --publish` for packages whose gates A-H all pass and whose notice is live (the gate code,
canary, batches, smoke test and rollback are unchanged) -> release records (queue row live and counts,
`readmes.page`, index row, release record, review records) as one scoped commit pushed fast-forward over HTTP/1.1
from a fresh worktree. Any doubt records `blocked: <reason>` and stops that part; nothing is forced.
Status: `~/.local/share/gri-models/status.md` and `status.json` (`status-dry.*` for `--dry`), log `nightly.log`
(rotating), history `history.jsonl`. Kill switch: create `~/.local/share/gri-models/PAUSE`. `GRI_MODELS_HOME`
moves that folder (tests).

## Listing checks (photos, sizes, reach)

The 3D review also checks the GRI listing a model belongs to, because a correct model next to
a wrong photo or wrong figures still misleads visitors.

- `python -m gri_models.audit` compares every live model with its listing: height (humanoids,
  quadrupeds, mobile manipulators), joint count (arms), horizontal reach (arms, computed from
  the joint chain within its limits) and what the visual reviewers said about the listing
  photo. Results in `registry/AUDIT.md`. A flag is a question, not a verdict: family listings
  shown with one disclosed version, for example, differ on purpose.
- `python -m gri_models.review.photos` checks listing photos the index took from a page that
  does not name the robot (a series page, a home page) or from another website. Each photo
  gets a packet in `review/photos/<slug>/` (the photo, the maker's own product images and
  videos found independently, the listing facts) and a sandboxed reviewer decides whether it
  is a product photo of this robot (`product_photo`, `category`, `identity`; sister sizes of
  one family count as the same robot).
- A photo is removed only when reviewers of two different model families both say it is
  wrong. One failing review asks for a second opinion; disagreement keeps the photo. The
  removal records the reviewers' reasons in `image_meta.qa.why` and `image_meta.photo_review`,
  and the listing falls back to the category silhouette until a correct photo is found.
  Photos supplied by the maker (`image_meta.original`) are not checked again.

## Costs

`app_settings.spend_limit_usd = 0`. Reviews use the existing ChatGPT subscription and local
Ollama models; renders and checks run on the Mac CPU; storage stays inside the current
Supabase plan. Free hosted model tiers hit their limits and are not relied on. GPU rental,
paid APIs (Tripo etc.) and new subscriptions are not used.

## Limits

- AI approval does not replace missing engineering evidence or licence permission.
- Renders are flat-shaded CPU images; fine surface detail and textures are judged loosely.
- Reviewers see public reference photos, which may show another variant or accessories; the
  prompt asks them to say so instead of guessing.
- Two reviews from the same family (GPT) in separate sessions are less independent than two
  families; the local Qwen second opinion is used when the Mac has capacity. The Mac's GPU is
  shared with other jobs: when a large model of another job occupies it, local reviews stall
  (one took over 20 minutes without an answer), so the evidence review falls back to GPT in a
  separate sandboxed session (29-30 Nov 2026: 28 packages). The daily worker pass still tries
  the local model first for new packages.
