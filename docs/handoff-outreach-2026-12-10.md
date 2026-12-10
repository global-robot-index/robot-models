# Handoff: daily maker outreach, inbox and source watch (10 Dec 2026)

Self-contained note for the next agent session. Read it top to bottom once; afterwards the **daily checklist** (last section) is enough.

## 1. Where we are

- GRI lists **2,142** robots/components. **223 are live** as free browser 3D models. **1,305** are `source_audit_pending` (no usable source found yet; this is "not yet audited", not "no source exists"). Others: 525 `source_audit_incomplete`, 30 `manufacturer_source_requested`, 34 `existing_permission_or_identity_request`, 6 `held_variant_identity`, 7 `held_asset_rights`, 1 `held_asset_licence`, 11 `held_source_geometry`, 1 `duplicate_reconciliation` (`registry/coverage-queue.json`, counts as of 7 Dec).
- Discovery is no longer the bottleneck. The 253 manufacturers with pending listings were swept three times (`registry/manufacturer-geometry-sweep-2026-12-07.json`, `-deep-2026-12-08.json`, `-continuation-2026-12-08.json`): no fully eligible candidate left. What unlocks the rest is **makers' answers on licence and variant**.
- Rule that never changes: a model is published only through the normal gates (packets, visual review, evidence review, `decide`), never because someone wrote "yes" in an email.

## 2. Open threads (nothing is resolved yet; nothing here is a verified grant)

### Email through HighLevel (sender julien@globalrobotindex.com; thread lives in the contact's conversation)

| Maker | Address | Sent | HighLevel id | State |
|---|---|---|---|---|
| Efort | socialmedia@efort.com.cn | 3 Dec | highlevel:OWZWmsfnABTNrQUnSu8o | no reply seen |
| Inspire Robots | info@inspire-robots.com | 3 Dec | highlevel:darRl8LBfZhj3xAxKort | no reply seen |
| Yaskawa Motoman | info@motoman.com | 3 Dec | highlevel:tYaJ9leZpoIyh7An65Xz | no reply seen (MPX3500 licence hold is separate) |
| Hubei Kofon | info@kofon.com.cn | 3 Dec | highlevel:BkDrQUnrRAu2G4Wad1GK | no reply seen |
| MOONS | info@moons.com.cn | 3 Dec | highlevel:7q6PCpJuYiJBfencvMeG | no reply seen |
| EYOUBOT | fae@eyoubot.com | 3 Dec | highlevel:0GH2X5c1P50HYTBihnKr | no reply seen |
| Comau | contact.de@comau.com | 3 Dec | highlevel:EhIQuSZzD98lVsLtrAmV | no reply seen |
| CubeMars | info@cubemars.com | 3 Dec | highlevel:1rtievUWQEONFcAxDzcb | no reply seen |
| Hikrobot | info@hikrobotics.com | 3 Dec | highlevel:5pwFJBe79KolZLVNioAM | no reply seen |
| Hanwha Robotics | rbt_sales@hanwha.com | 3 Dec | highlevel:g3hPUVImiLsrOMx6nYIH | no reply seen |
| Leadshine | store@leadshine.com | 8 Dec | highlevel:wWgYDgv181pAGcZiKj3b | **live thread, see below** |
| Ghost Robotics | support@ghostrobotics.io | 8 Dec (+ follow-up) | highlevel:syMAOE43EsopROY8kfpD, follow-up highlevel:dZjquNElJWQlYtp59RW0 | only a ticket auto-reply (Freshdesk); waiting for a human |
| HEBI Robotics | support@hebirobotics.com | 8 Dec | highlevel:UhjK14ye8yVQ8QdlFBwr | no reply seen |

**Leadshine live thread** (showyee@leadshine.com, S&A engineer; internal forward from Chris Li, Leadshine America sales manager). On 9 Dec they asked who provided the file, whether other suppliers' files are involved, and for screenshots of a converted result, and wrote "approve the authorization if Leadshine does not have no problem". That is **engagement, not a grant**. We answered on 9 Dec (highlevel:RNRw03VVdoUZEW28injC; text `docs/requests/2026-12-09/leadshine-reply.html`) and added R&D engineer Mr Zhang. DH116 / DH116S / DH2116 stay held until Leadshine gives written BSD wording (version, copyright holder, notice text) and the variant mapping. The job never writes to leadshine.com (`do_not_auto`); a human or agent answers this thread.

Other email campaigns share the same sender and location: the site's own maker-invitation cron (`/api/cron/outreach`, tags `gri-maker`, pilot list in `app_settings.outreach_pilot`) and a separate pricing-request campaign (tag `gri-price-request`: Harmonic Drive, Neura, Rainbow Robotics, Astribot, etc., 8-9 Dec). The daily job counts all of them (see "Guards").

### GitHub issues opened as `Jul010101` (16 in total; `gh api repos/<repo>/issues/<n>/comments`)

| Maker | Issue | Opened |
|---|---|---|
| JAKA | https://github.com/JakaCobot/jaka_ros2/issues/6 | 2 Dec |
| AUBO | https://github.com/AuboRobot/aubo_description/issues/6 | 2 Dec |
| EngineAI | https://github.com/engineai-robotics/engineai_robotics_description/issues/1 | 2 Dec |
| Galaxea | https://github.com/userguide-galaxea/robot_descriptions/issues/7 | 2 Dec |
| FAIRINO | https://github.com/FAIR-INNOVATION/frcobot_ros2/issues/40 | 2 Dec |
| Fourier | https://github.com/FFTAI/Wiki-GRx-Models/issues/6 | 2 Dec |
| Kawasaki | https://github.com/Kawasaki-Robotics/khi_robot/issues/100 | 2 Dec |
| LinkerBot | https://github.com/linker-bot/linkerhand-urdf/issues/37 | 2 Dec |
| ROKAE | https://github.com/RokaeRobot/rokae_ros2/issues/1 | 2 Dec |
| Pollen (Reachy Mini) | https://github.com/pollen-robotics/reachy_mini/issues/1435 | 2 Dec |
| Leju KUAVO 5-W | https://github.com/LejuRobotics/kuavo-ros-opensource/issues/6 | 8 Dec |
| Neuromeka Moby | https://github.com/neuromeka-robotics/moby-ros2/issues/2 | 8 Dec |
| DOBOT ATOM | https://github.com/Dobot-Arm/dobot_atom_ros2/issues/4 | 8 Dec |
| ZsiBot L1-W | https://github.com/zsibot/genisom_model/issues/2 | 8 Dec |
| Petoi Bittle | https://github.com/PetoiCamp/ros_opencat/issues/12 | 8 Dec |
| RealMan RMG22-65 | https://github.com/RealManRobot/Dev_Center/issues/1 | 8 Dec |

All were open with no maker reply when the registry was last read (the job re-reads them every run). Universal Robots was approached by email through the old Resend path on 2 Dec (`resend:01a234fd-...`, no HighLevel record); never use Resend again.

Not sent on purpose: Yaskawa MPX3500 issue (drafted, dropped), Orbbec Gemini (a geometry bug, not a licence unlock), DJI RoboMaster (standing hold), dexh13 (explicit user hold: do not revisit).

## 3. The daily job (`ops/outreach_daily.py`)

LaunchAgent `com.gri.models.outreach`, every day 09:15 local, `RunAtLoad` false. State in `~/.local/share/gri-models/outreach/`. It **never builds, reviews or publishes models, never opens a browser and never touches the website**. All mail goes through `data/pipeline/ghl_mail.py` (HighLevel, the only allowed email path).

| Stage | What it does |
|---|---|
| A inbox | Reads HighLevel conversations (30-day look-back) and new comments on the 16 issues. Classifies each inbound item: `GRANT_CLAIM` (exact words quoted, never treated as verified), `QUESTION`, `AUTO_REPLY` (ticket templates, out-of-office, echoes of our own mail), `REFUSAL`, `BOUNCE`, `UNSUBSCRIBE`, `OTHER`. Writes `inbox.md` (newest first, with a **NEEDS AGENT/HUMAN** section). REFUSAL/UNSUBSCRIBE suppress the whole maker's domain, BOUNCE the address, permanently. It never answers GRANT_CLAIM, QUESTION or REFUSAL. |
| B plan | Picks up to **20 new makers/day** (hard cap) from the 253 swept manufacturers with pending listings, ranked by pending count, plus due follow-ups (cap 10). Needs a **business role address (sales@, info@, contact@, business@, ...) that is either in `maker_contacts` (database) or literally printed on the maker's own official site** (homepage + contact/about pages, read-only, robots.txt honoured). Addresses are never guessed or pattern-generated, free-mail and personal-name addresses are refused, and the source URL of every address is recorded. Skips: makers in the registry, makers covered by the site's own invitation campaign, anyone with a HighLevel conversation (any campaign) in the last 21 days found by address and by domain, anyone with an inbound reply in the last 14 days, suppressed addresses, Leadshine. Two kinds: **generic ask** (up to 5 of their listings, what we do, one A/B/C question, bilingual EN+ZH for Chinese makers) and **specific ask** (held source with exact repo@pin, file and the registry's own blocker sentence quoted verbatim; falls back to generic when the facts are not sufficient). |
| C send | Sends only if `LIVE` exists and `PAUSE` does not, Mon-Fri, from 09:15 to 18:00 local, 60-180 s between emails. Skipped entirely when HighLevel shows **40 or more** outbound emails from julien@ in 24 h (any campaign), or when failed/bounced sends exceed 10% over 3 days. Stops at once on any send error or HTTP 429. Max 2 emails per maker ever; one follow-up (subject `Re: ...`, same thread) after 7 days of silence; one GitHub bump comment after 14 days of silence on an issue nobody answered. Each email gets the line "reply STOP and we will not write again". Each send is recorded in `ledger.json` and, via a scoped commit pushed from the job's own worktree `~/Projects/GRI/worktrees/models-outreach-release`, in `registry/coverage-outreach-2026-12-10-daily.json`. |
| D watch | Weekly: for every held source repo (and the named maker repos), a GitHub check for an added LICENSE/NOTICE file, a licence detected by GitHub, or a moved default branch. Every run: published GRI listings (read-only database) that are not in `coverage-queue.json`; for new manufacturers a bounded GitHub check (repo owner must match the maker, URDF/MJCF/STEP/STL present, permissive licence, pin recorded). A candidate that looks eligible is only **flagged in `status.md`**; the job builds nothing. |

Each stage fails safe on its own: an error in one never loosens another, and every skipped candidate is counted with its reason in `status.md`.

### Controls

```
ops/outreach_daily.sh status      # launchd state, PAUSE/LIVE flags, last status.md
ops/outreach_daily.sh pause       # kill switch (touch PAUSE): the job exits at once; a running batch stops before its next email
ops/outreach_daily.sh resume
ops/outreach_daily.sh live        # ENABLE SENDING (creates LIVE). Do this only when Julien says so.
ops/outreach_daily.sh unlive      # back to plan-only
ops/outreach_daily.sh dry         # whole walk, nothing persisted, nothing sent (status-dry.md, inbox-dry.md, outbox-dry/)
ops/outreach_daily.sh run         # launchctl kickstart (a real run; sends only with LIVE)
ops/outreach_daily.sh watch       # stage D only, forced
ops/outreach_daily.sh ack <id|all> # mark inbox items handled once an agent/human dealt with them
ops/outreach_daily.sh install|uninstall
```

**Right now the LaunchAgent is installed and LIVE does not exist: the job plans, reads the inbox and watches, but sends nothing.** Optional `config.json` in the state folder can only make limits stricter (cap 20, 40 per 24 h, 2 emails per maker, 7/14/21-day rules are floors/ceilings in code). `followup_legacy: true` would also follow up the 3 and 8 Dec emails after 7 days of silence (off by default; none of them is due before 10 Dec evening, and Ghost already had its follow-up).

State files: `ledger.json` (sends with HighLevel ids, makers, suppression list, inbox items, GitHub thread cursors, watch baselines), `inbox.md`, `status.md/json`, `outbox/<date>/NN-<maker>.html|json` (the rendered emails of each plan), `contact-cache.json`, `outreach.log`, `launchd.log`.

### What the job does not do

It does not verify a grant, answer a maker's question, build or publish a model, edit the registry queue, contact anyone without a published business address, email twice within 24 h, write to Leadshine, send on weekends, or send from any other sender/service. Sample plan of the first 20: `docs/requests/2026-12-10/` (rendered emails + `plan.md`).

## 4. When the inbox shows a GRANT_CLAIM

1. Open `inbox.md`; the exact words are quoted. Treat them as a claim from an unverified person.
2. Independently verify before anything else: who wrote it (an address at the maker's own domain, a maintainer of the official repo?), **which assets it covers** (exact repo@pin, files, STEP/URDF/meshes, which variants and sensor options, which listing slugs), **under which licence/terms** (full wording and copyright holder; a generic "BSD" is not enough, no version may be inferred), and whether the grant is written (email text or a LICENSE/NOTICE commit). Anything missing: reply asking for it (by hand, never automatically); the item stays a hold.
3. Record the verified wording and the evidence (hashes of the files used) in a registry file, update the queue row (`coverage-queue.json`) and reply thanks.
4. Only then build through the normal gates: `python -m gri_models.review.run packets <key>` -> `visual` -> `evidence` -> `decide`. The licence notice must be **deployed to the site first** (`public/licenses/3d-models.txt`; gate H checks the live file), then `decide --publish` (canary, smoke test, automatic rollback). `ops/nightly.py` does this for staged packages (03:30 job); do not touch `ops/nightly*`.
5. `ops/outreach_daily.sh ack <id>` the inbox item and note the outcome in `registry/`.
6. A REFUSAL or STOP is final for that maker: the job already suppressed it; do not argue.

## 5. Held candidates and what unlocks each

| Candidate | Hold | Unlock |
|---|---|---|
| Leadshine DH116 / DH116S / DH2116 | `held_asset_rights`; archive at store.leadshine.com says "BSD" with TODO attribution; store terms forbid copying without written permission | Written BSD wording (version, copyright holder, notice) + mapping of the files to DH116 / DH116S / DH2116 (A1 / current sensor options). Live thread, see section 2. Evidence: `registry/leadshine-dh116-evidence-2026-12-06.json` |
| RealMan RMG22-65 | `held_asset_licence`; official STEP+URDF in `RealManRobot/Dev_Center@95ce7d63` verified, no licence file | Licence answer on issue #1, or a LICENSE file in the repo (the watch will notice) |
| DOBOT ATOM / ATOM Max | `atom_urdf/package.xml` says Apache-2.0 but no LICENSE/NOTICE; four variants (p2, p3, w_p2, w_p3) | Confirmation of Apache-2.0 for the model files + which variant is ATOM and which is ATOM Max (issue #4; pin 695c8da4) |
| Leju KUAVO 5-W | `held_asset_rights`; `LicenseRef-Leju-MIT-BSD-Unresolved`; hand/camera mesh provenance; MaxB vs `biped_s300063` mapping | BSD terms/notices, copyright holder, variant mapping (issue #6) |
| Ghost Robotics Vision 60 | `held_variant_identity`; Apache V4 Xacro (GhostSDK@b67ae68c) built, visual passed; frame length 980.57 mm vs 950 mm spec, shapes differ from photo; generated V5 is proprietary | Maker dimensional/component continuity evidence for the listed Vision 60 5.4C; waiting for a human behind the ticket system |
| Neuromeka Moby | `held_variant_identity`; V3 with Indy7 built, visual passed | Maker mapping of `moby_rp_v3` to V3.3 (issue #2) |
| ZsiBot L1-W | `held_variant_identity`; BSD source has different wheels/lower legs (140.786 vs 159.861 mm wheel diameter; 12 of 17 meshes differ) | Maker evidence for this configuration or acceptance as a simulation simplification (issue #2) |
| Petoi Bittle X V2 | `held_asset_rights`; ROS meshes vs separate Petoi non-commercial geometry terms | Written statement of commercial rights for the exact meshes + V2 identity (issue #12) |
| FAIRINO, JAKA, AUBO, EngineAI, Galaxea, Fourier, Kawasaki, LinkerBot, ROKAE, Pollen Reachy Mini | permission/licence questions open since 2 Dec (the 10 issues above); Fourier GR-1 also `held_variant_identity` (GR1T1 directory vs gr1t2 URDF tag) | A licence answer or a LICENSE/NOTICE commit in the repo |
| HEBI H-series actuator | public `hebi-cad@e5e60dcd` has no licence | Licence line or file from HEBI (email 8 Dec) |
| Yaskawa MPX3500 | `held_asset_rights`; root Apache-2.0 vs package BSD unreconciled; L-type vs generic listing | Reconciled terms + L/R variant decision |
| 1X EVE | `held_variant_identity`; historical R3 with qb hands vs later fabric-covered EVE | Maker statement or accept a re-labelled historical listing |
| Epson GX8 | `held_variant_identity`; available GX8-C452S, listing is GX8-A652S; issues disabled, no public email | Exact licensed A-generation geometry (web form only) |
| Geometry holds (not unlockable by a reply): Dobot CR6AL, MiR250, Robotnik RB-Vogui, Orbbec Gemini family (-25 m origin bug upstream) | `held_source_geometry` | A corrected official file; the watch will show moved branches |
| DJI RoboMaster S1 / EP Core | standing hold, no additional outreach | Julien's decision |

## 6. Daily checklist (next agent, about 10 minutes)

0. First run state (10 Dec, 23:40 local): the inbox shows one item for a human, the Leadshine question of 9 Dec (already answered by hand, highlevel:RNRw03VVdoUZEW28injC): run `ops/outreach_daily.sh ack uaknaVvoXYbWQG1Yax4W` once Leadshine's next message is handled. The stage D baseline was recorded for 25 repos; 480 published GRI listings were not in the coverage queue yet (other sessions keep publishing; the queue needs a refresh before the pending pool is trusted again).
1. `ops/outreach_daily.sh status` : launchd loaded? PAUSE/LIVE flags? last run time and errors in `status.md`.
2. Read `~/.local/share/gri-models/outreach/inbox.md` : handle every item under **NEEDS AGENT/HUMAN** (section 4 for grants; answer questions by hand, e.g. Leadshine). `ack` each item afterwards.
3. Read the **Watch** section of `status.md`: any `CHANGE` (licence file added, branch moved) or `FLAG`: verify by hand (licence text, exact files, variant), then run the normal gates; never publish from a flag alone.
4. Look at the plan in `status.md` and a few files in `outbox/<today>/`: wording sane, addresses plausible, no duplicates. If anything looks wrong: `ops/outreach_daily.sh pause`, fix, `resume`.
5. Check HighLevel (Conversations) for replies the job could have misclassified (the job only reads; unknown handling is "needs human").
6. Only with Julien's go: `ops/outreach_daily.sh live` (and `unlive` to stop sending at any time). After a send day, confirm `registry/coverage-outreach-2026-12-10-daily.json` was pushed (status.md says so) and the bounce rate in status.md stays under 10%.
7. Before touching code: tests `python -m pytest -q tests/test_outreach_daily.py tests/test_outreach_email.py`.
