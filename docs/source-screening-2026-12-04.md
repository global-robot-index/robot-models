# Additional source screening — 4 December 2026

These are bounded screening results, not a claim that all available robot
models have been exhausted. Last reconciled coverage: 208 published 3D models
among 2,142 published listings.

## ROBOTIS publication and ongoing candidates

HX5-D20-MLT (`fc7b5324a821`) and MRT (`00884d2e9e54`) passed independent
reviews and publication smoke checks. Recovery supplied original SKU drawing
PDFs, full-page image/text and pinned maker lineup documentation with hashes;
the earlier inaccessible-evidence holds are resolved.

DexHand021 Mass Production is built as a static left-hand exterior: 57 visual
bodies, no animated joints, one group and orbit-only controls. Ten explicitly
identified nonphysical markers are omitted with shape/dimension checks; physical
geometry and source kinematic relationships are preserved. Independent review
is running. Marker support passed 262 full-suite tests and a separate 26-test
targeted run. No hardware DoF is inferred from the viewer's disabled animation.

DexHand's first evidence review identified a listing error: 19 active DoF
confused the maker's 19 total DoF with the SDK's 12 active DoF. Standard
curation retired row 2277 and created active-DoF row 15585 with pinned SDK
source 7319; total-DoF row 2276 remains 19. All other specs, photo and status
were preserved. The persistent correction is
`data/pipeline/data/curated/dexrobot-dexhand021-mass-production.json`.
Facts were refreshed; a separate photo-identity check is still pending before
rerunning evidence review.

Kepler K2's 53-mesh candidate is complete but lacks a verified geometry licence
and exact V20A retail mapping. ROBOTO_ORIGIN's 24-mesh description is explicitly
CERN-OHL-W-2.0, not its training module's BSD licence; compliance and the separate
appearance module still need assessment. Both bounded findings are in the queue.
Newly published Throwbot 2 and Taurob Inspector V8 joined the unaudited queue.

## Six newly published drone listings

Bounded searches of Deep Trekker product/support resources for DTG3, PHOTON,
PIVOT, REVOLUTION and SPECTRA found no complete robot-geometry download with
verified redistribution rights. Direct product requests returned 403, so some
evidence was indexed official content. Photogrammetry outputs, a canoe example,
wireframe illustrations and the physical die-cast DTG3 paperweight are not robot
CAD. Public repository discovery did not establish an eligible asset.

WingtraRAY product, technical-specification PDF, getting-started resources and
the inventory of fourteen Wingtra software repositories did not establish an
eligible RAY assembly. RAY is not WingtraOne GEN II; survey OBJ exports describe
mapped sites, not the aircraft. Neither audit establishes worldwide absence or
an explicit rights denial. Six queue rows now record incomplete source audits
with their exact official product URLs; no outreach was sent.

## RH56E2 listing correction

Verified the maker's RH56E2 table independently: six active degrees of freedom,
twelve joints; seventeen refers to tactile-sensor modules. Standard curation
retired erroneous `active_dof=17` row 3728 and created `active_dof=6` row 15584
with maker source 104. Existing `dof=6` row 6407 and all other specs were
preserved. Persistent record:
`data/pipeline/data/curated/inspire-robots-rh56e2.json` (GRI workspace path).
The model remains held on mesh-rights provenance, not geometry completeness.

## XT32 and OS1 follow-up

Hesai XT32 has a built static-exterior candidate from Clearpath's pinned
`b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee` sensor description, BSD-3-Clause.
The listing-linked maker brochure specifies 76 mm height and 100/103 mm
top/base diameters; the mesh matches those dimensions. Its 108.753 mm full
X envelope includes the connector projection. One body, no joints, orbit only;
Independent reviews passed. XT32 is published as `90e713d9d8f2`; public
page, GLB, preview and front-image smoke checks passed after one site-health
timeout delayed the initial publication attempt. The omitted trailing cable
remains explicitly disclosed.

ROBOTIS HX5-D20-MLT/MRT and XT32 licence notices deployed in site commit
`ebb3c83`, Vercel deployment `dpl_7X1MnJwzidrLuZEsyG52b1UVwTeH` (READY,
aliased to production). This deploy is notice preparation, not publication
approval; independent model reviews remain required.

Following XT32 publication, live DB reconciliation found **206 models among
2,140 published listings**. Six newly published listings (five Deep Trekker
underwater vehicles and WingtraRAY) were added to the unaudited queue; no
existing published listings disappeared. ROBOTIS reviews initially lacked
accessible SKU PDFs and, for the left hand, a real product reference image.
Evidence recovery is in progress; these hands have not been published.

Ouster OS1 remains an incomplete source audit: the Clearpath capless mesh
matches Rev7-family dimensions, while the listing performance matches Rev8.
Optional base/halo/fins cannot establish generation equivalence. The audit
also flags the stored listing photo as OS1 Max on the current maker page
(https://ouster.com/products/hardware/os1-lidar-sensor); this needs an
independent photo check. No photo was deleted and no OS1 model was published.

## Cached maker repositories

57 checkouts representing 55 repositories received filename/identity screening,
including URDF, Xacro/macros and MJCF/XML. This was not a fresh dependency and
licence audit of every repository. No additional conversion-ready exact match
was established in that pass. The ROKAE checkout was initially excluded because
a parallel audit owned it; subsequent suggested CR-series additions were
already represented in `catalog.py`, not new coverage.

P7 at Linker Sim historical revision
`e84cdc2b663510b07de335ceeef37f6185ed5a66` has none of its 16 referenced LFS mesh
payloads in the local cache. No licence was established across nine P7-bearing
refs, and retail identity remains unresolved. Missing cached bytes alone do not
prove the upstream payloads are unavailable.

## robot_descriptions and Menagerie

All 272 inventory records were screened against the current queue and catalog:

| Stored-proposal disposition | Records |
|---|---:|
| Published proposals already cataloged/live | 54 |
| Proposes a missing published listing | 20 |
| Proposals only outside the published queue | 3 |
| No stored proposal | 195 |

These are description records, not unique robots. Of the 20 missing-listing
proposals, 17 were identity mismatches and three were the existing UR15/20/30
graphical-documentation permission holds. Typical false matches were ANYmal
B/C/D to X, hydraulic to electric Atlas, Franka FR3 to Fairino FR3, and
DEX-EE to DEX-EE Chiral. The 195 unmatched records were name/maker-screened but
not all subjected to complete source-closure audits.

One additional lead merits follow-up: `1x-eve`, using original Halodi EVE R3
sources rather than the unlicensed aggregation. The cached aggregation has
25 unique mesh dependencies, nine absent qb_hand meshes, and no repository
licence. The upstream source, hand rights and exact generation mapping are
under separate investigation.

## New manufacturer-source findings

- **Neuromeka Moby RP:** official `neuromeka-robotics/moby-ros2` at
  `8bd5c2a52d155e883e329f294fb87a6930f2aaaa`, entry
  `moby_description/urdf/moby.urdf.xacro`, `moby_type:=moby_rp`.
  AMRs are eligible. Root MIT, package BSD-3-Clause and Intel Apache notices
  require accurate aggregation; mixed permissive licences are not themselves
  disqualifying. Exact configuration and third-party sensor mesh provenance
  are undergoing further verification.
- **Moby Agri:** the Agri generation block is commented out and visual YAML
  points to nonexistent mesh paths in both ROS2 and ROS1 sources. Mesh files
  alone do not establish a complete working robot description.
- **Topstar:** `MatrixZTlab/topstar_ros2` at
  `bb45f54dc6a311e56d5eb06470787c89e5532518` contains H1/H2 humanoid work,
  not the queued R/TRH/TRV industrial robots. No whole-repository licence was
  established. Earlier claims that it supplied licensed industrial variants
  were not substantiated.
- **Siasun:** the 3Dfindit catalogue returned HTTP 403. Product pages establish
  product identity but no exact downloadable, licensed geometry was verified.

No outreach was sent in these audits. The approved ten new requests have
already been used. No new models were published on the strength of screening
alone.

## Permission-thread check

On 4 December, all ten existing GitHub permission threads were checked:
JAKA, AUBO, EngineAI, Galaxea, FAIRINO, Fourier, Kawasaki, LinkerBot, ROKAE
and Reachy Mini. All remain open with zero replies from other accounts.
No comments or duplicate requests were sent. This check does not cover email
replies and establishes no new permission to publish.

## EVE and Moby candidates — independent review outcomes

- **EVE:** complete source closure established at
  `robot-descriptions/halodi-robot-models@5d1d5eb3c15c9979f94b9611142158b9d80127ba`,
  with Apache-2.0 Halodi and BSD-3-Clause qb notices retained. Candidate has
  66 visual bodies, 23 moving joints and authentic 1.827 m height. Historical
  maker imagery supports lineage, but the independent reviewer did not approve
  association with the later industrial listing. Wheels incorrectly grouped
  as feet were corrected in catalog overrides and the rebuilt manifest was
  checked. Visual re-review remains pending while identity is held. No publication.
- **Moby RP:** the older default configuration is not the listed V3.3.
  Current pinned `moby_rp_v3` does produce a 959.1 × 659.1 × 601.3 mm platform
  with Indy7 and 14 moving joints. Visual review passed. The original maker
  company-profile PDF, page 23, was supplied locally with SHA-256
  `30289278c6252dc36403b0d5ff35ad87e9198e887e497cb28522729dc3287729`.
  It confirms V3.3's 960 × 660 × 600 mm platform and equipment. The independent
  reviewer still held identity because no explicit maker mapping from the
  repository's V3 selector to V3.3 was found. Matching dimensions alone were
  not treated as approval. No publication.

These holds do not establish that the assets are unusable in all contexts.
Neither will be retried against unchanged evidence merely to seek a passing
verdict. The next audit covers additional published hand/end-effector models.

The technical policy now recognizes the two exact combined permissive
expressions `Apache-2.0 AND BSD-3-Clause` and `MIT AND Apache-2.0`, with both
original notices required. Unknown, copyleft and restrictive expressions retain
their existing treatment; no general expression parser or review-gate bypass
was added. Both candidates now pass technical build checks but retain their
independent identity holds. Full Python suite: **236 passed**.

## Genisom L1 conversion and next bounded source audit

The base `l1` candidate now builds from the official BSD-licensed
`zsibot/genisom_model` commit `e6aa98e22d38ae3fdf4d448f79820295e78e83a5`,
`zsl-1/urdf/ZSL-1.urdf`. All 17 meshes match the maker's labelled base-L1
archive. It has 17 visual bodies and 12 moving joints; unscaled dimensions are
626.760 × 376.306 × 414.056 mm, compared with nominal 630 × 360 × 415 mm.
The width discrepancy and source effort/velocity metadata are disclosed.
Independent visual and evidence reviews passed. L1 is published as
`e2edfd8aa7f1`; public-page, GLB, preview and front-image smoke checks passed.
Live reconciliation now reports **209 models / 2,142 published listings**.
Its original BSD notice is deployed in site commit `eafa046`,
deployment `dpl_CLaArEMCuU7MyHp9GZyxGh3NdNxY`.

Six further queue entries now record bounded findings: M1 has a complete
29-mesh maker archive but no established geometry licence; L2 has an exterior
STEP whose geometry completeness and redistribution rights remain unverified;
L1 Maker, SP1 and NE01 have no exact licensed asset established by the inspected
maker repositories; Robbyant's download page labels R2 URDF “Coming soon.”
These findings do not imply that no other source exists.

L1-W's comparison established actual geometry differences: 140.786 × 48 mm
wheels versus approximately 159.861 × 58 mm in the maker's retail archive,
plus different exposed lower-leg surfaces and hub covers. It is held for
identity evidence; different hashes alone were not used to reach that decision.
The listing's total DoF was corrected through standard curation from 12 to 16:
maker specifications distinguish 12 leg-joint modules and four wheel motors.
Row 13099 was retired; row 15588 cites source 7320. Other specs and listing
fields were preserved. The source comparison is recorded in
`review/l1-w/source-identity-audit.json`; the correction does not resolve the
geometry hold.
DexHand's active-DoF correction is saved, but its photo
still awaits the required independent second-family opinion before removal.

The next candidate is KingKong Jumper: the maker directly links its licensed
41-mesh URDF, and its visible parts match current maker/preorder imagery. That
imagery is explicitly an engineering prototype; the candidate will disclose
unverified final-production appearance and pose-dependent dimensions rather
than claim a final-production match. Jumper is now published as `af9c05cebf7c`
after independent visual/evidence passes and successful public-page, GLB,
preview and front-image smoke checks. Its availability was corrected from
commercial to pilot/preorder using maker retail source 7321, which states
March 27, 2027 dispatch. The licence/NOTICE deployment is site commit `123cdc3`,
deployment `dpl_5ZAZJJZxJfRfsh6f1Z77aY35xwzY`.
Live reconciliation: **210 / 2,142 published listings**.

The Ghost audit found an important source distinction: generated V5 has a
file-specific proprietary prohibition and is excluded. Original
`vision60.urdf.xacro` with `v4:=true decimated:=true box_viz:=false
use_gazebo:=false` selects five included meshes under the description package's
Apache grant, without restricted-V5 derivation or guessed asset substitution.
That community-preserved maker V4 candidate is being converted and will be
independently reviewed; it is not yet live.

### Resumed after connection interruption

- DENSO VSA's explicitly labelled VS060 representative passed both independent
  reviews and publication smoke checks; live version `7c2f76b25146`. The licence
  deployment `dpl_3GJoupyDWEHFX5Ud51zw8YrQWZqC` was confirmed Ready rather than
  redeployed. Queue now records 211 live entries out of 2,142 listings.
- Ghost V4 remains held after the physical comparison: its rigid frame is
  980.57 mm long, exceeding the current maker's 950 mm overall specification;
  body width and leg/foot details also differ. Pose cannot resolve a rigid-frame
  length discrepancy. More current-variant evidence is required.
- CR10A reach correction applied through normal curation: old row 10813 used
  CR10AS's 1525 mm figure; current row 15589 gives CR10A's 1300 mm working radius
  from maker source 7322. Persistent correction is in the pipeline's
  `data/curated/dobot-cr10a.json`.
- DexHand021 Mass Production's wrong S-model photo was independently rejected
  by GPT-6.1 Terra and Claude Sonnet 5.5. Normal photo workflow removed it while
  retaining the URL, reasons and both review records in image metadata. Its
  active-DoF correction is already saved (12 active, 19 total). Fresh 3D reviews
  are running against those corrected facts; no publication claimed yet.
- New bounded source audit is running for remaining Efort, ROKAE and Comau
  listings. Earlier family-level findings are not treated as exhaustive.

### Efort / ROKAE / Comau current-source follow-up

Screened 109 Efort, 41 ROKAE and 33 Comau pending rows against current official
repositories and CAD indexes; **zero newly eligible imports established**.
This is an identity/source screen, not 183 complete geometry audits.

- Efort's official download index
  `https://www.efort.com.cn/en/index.php/service/downservice/162.html`
  has exact labels for 105 of 112 queued Efort products (including existing
  outreach rows). These are page matches, not usable-model counts. The exact
  ER10-3-900 lead exposes `ER10-3-900 Robot Modeling V1.2.STEP` at
  `https://download.efort.com.cn:20250/en/web/upload/2024/08/13/17235139495712jr7pz.step`.
  Assembly completeness and redistribution rights remain unverified. The index
  lacks ECR12-1400, ECR20-1800, ECR7-900, ER10-1600, ER6-1400, ER6-2000 and
  GR3100-1400. Existing Efort requests were not resent or expanded.
- ROKAE `rokae_ros2` main remains
  `d6a508c38513d4c39b2f10f14275d0e26df7fb43`. Existing eligible models are already
  covered; CR7's approximately 1.2 m source versus listed 988 mm and CR35's
  contradictory header/geometry remain identity issues. Six-axis CR20 is not
  evidence for five-axis variants. No NB/XB/ZR6 description surfaced. European
  representative CAD page has unresolved shortcodes, not verified assemblies.
- Comau's five current main branches exposed no additional exact pending
  variant. Pins: COMAU-ROS-DRIVER `1efb11d32cf5beb63c2e2c6646636284a9371cb3`,
  COMAU-ROS2-DRIVER `13af064b7a2b9fc1db3b24fb1d514850903e84cb`,
  MyCo-ROS `ea03a1d459a8329c5a8e08fdd7d46e2f0b8adfae`,
  MyCo-ROS2 `069d868d02f2e96db58206113fe7069661a048b1`,
  Safe-MyCo-ROS2 `d570231428fd70c1359307343639a4e55e60679e`.
  S-13's official CAD ZIP contains `CR82485700-LWA-00.STEP`, archive SHA-256
  `884520984db0b7c28e68e0bce7b7ad8171b9825d9d1c2cdb1adeedf25cdbe88f`.
  Website legal notes explicitly restrict copying, modification and commercial
  derivative use without prior written consent; separately licensed GitHub
  assets do not extend that permission to this CAD. Geometry not yet validated.

Next bounded audit covers Geek+, Quicktron, ForwardX, Keenon, Pudu and SEER.

### Mobile/service source screen: 79 further pending listings

Geek+ 19, Quicktron 18, ForwardX 12, Keenon 12, Pudu 11 and SEER 7 were
screened against public resources; zero complete eligible sources established.
This does not establish worldwide source absence.

- Geek+ official product-brochure/download resources and virtual warehouse
  experience did not establish exact assembly geometry or redistribution rights.
- Quicktron official M/C/F catalogue resources did not establish licensed
  geometry. A commercial M60 depiction is not any of the selected queued SKUs.
- ForwardX official Apex/Flex/Max resources include brochures and a login
  support portal. Commercial Max 1500-L CAD was not inspected as a freely
  redistributable source; Slim is a distinct variant.
- Pudu official `pudu-robotics/skills` at
  `ba5f3a3f4e3b2fd8049f8cf48c2865447ce5502c` has no robot geometry files in the
  complete recursive tree. Its API functionality does not supply geometry.
  Community BellaBot Sketchfab `5b2f342bbea3436bae3897592c5cb945` by
  `ryosuke.kurnia` is explicitly CC BY 4.0 (3,382 faces), but original download
  returned 401. Maker provenance, exact variant/dimensions and dependency
  closure remain unverified; retain as a specific lead.
- Keenon C40 Sketchfab `50be36c31f6943a2865db6451743c3d7` is CC BY 4.0 but
  explicitly “Generated with AI”. That grants rights to a depiction, not proof
  of authentic C40 geometry; it is not eligible as verified engineering data.
- SEER's public inventory contained 24 repositories including SDKs, drivers,
  maps and `wheelDog_RL`. No exact queued AMB/SBA/SJV/SLR assembly was established.
  `wheelDog_RL` and TCP-demo tree fetches failed: their contents were not audited.

Continuing separate audits of remaining education/small complete robots and
licensed actuator/component geometry.

### DexHand021 Mass Production published

After the active-DoF correction and independently confirmed wrong-photo removal,
fresh visual and evidence reviews passed. Version `71c12556df6f` is published
and passed public page, GLB, preview and front-image smoke checks. It is explicitly
an exterior-only display: orbit enabled, articulation and explode disabled,
because source joints do not represent the hardware's coupled actuation.
Nonphysical target markers are omitted with exact checked declarations; physical
meshes are preserved. Queue now records **212 live / 2,142 published listings**.

### Actuator and education follow-up

Screened 12 missing ROBOTIS actuators and 33 CubeMars actuators (three already
requested, not overwritten). Official ROBOTIS drawing leads include MX-106R
download 147, XC430 1691, XD430 2081, XD540 2084, XH430/XM430 158, XW430 2051,
XW540 1912. Family drawing labels alone do not resolve every suffix, and no
public redistribution grant was established. Official accessory-repo inventories
did not establish separate exact motor geometry rather than assembled links.

Poppy's `Robotis-library@e70f0baa2c4868e37b6a8723b642a39979a56ca1` contains
`MX-106.SLDASM` under CC BY-SA 4.0, credited to Matthieu Lapeyre and Alexandre
Le Falher with Poppy attribution. A focused audit is checking assembly closure,
CAD provenance and whether its connector/exterior really matches MX-106R.
ShareAlike is authorized subject to compliance, not treated as an automatic ban.

CubeMars has 20 distinct official 3D-drawing ZIP links. Inspected AK40-10 V3.0
KV170 ZIP is 275,977 bytes and contains just the matching STEP, with no licence.
Geometry availability is established; public redistribution and exact dimensions
are not. A separately licensed AK60 test-rig holder is not the motor itself.
No MyActuator or separate T-Motor queue entries matched this scope; TT Motor
Shenzhen is a different maker.

Education audit found complete community RoboMaster S1 / EP Core source
dependencies at `jeguzzi/robomaster_ros@a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3`.
Both are now being converted, with identity and mesh-provenance review pending.
The repository-wide MIT licence and the package's TODO declaration are recorded
explicitly. No publication approval is implied.

Dobot X-Trainer official code pin `5862c3ba4997ae0d4c41f69c73981353af3a8346`
points to external USD assets at
`dstx123/xtrainer-leisaac@fb140bf9d4bf7de8b71818df59b93a1cb4c0564a`;
no asset licence or complete layer closure established. Ozobot's official CAD
library offers accessories rather than a verified complete Evo robot. ELECFREAKS
32-in-1 has no established exact configuration with complete licensed geometry.

#### MX-106 focused follow-up: not ready

Poppy's actual LFS assembly and all five named part dependencies were retrieved:
motor body, HN05-i101, HN05-T101, MF128ZZ and RX64-CAP. Named dependency closure
is established, but full SolidWorks resolution/conversion is not. There is no
STEP/IGES in the pinned Poppy tree. Motor history includes `Imported1` plus
`Cut-Extrude1`; the source of imported geometry is not established. This proves
neither original authorship nor an unlicensed rehost.

The embedded preview does not expose the three-pin TTL versus four-pin RS485
connector needed to identify MX-106R. Cached body bounds differ from the nominal
maker dimensions and are not substituted for measured geometry. Configurations
U/T change horn/bearing suppression, not proven communication variants.
Official drawing 147 yielded a valid 447,204-byte MX-106R STEP, but its
redistribution rights remain unverified. CC BY-SA policy implementation is not
the current blocker; identity, imported-body provenance and conversion are.

### Remaining gripper audit

Official `DH-Robotics/dh_gripper_ros@f59f9c2f4bc8eb116448b1d798791424bf64e337`
contains complete validated STL payloads for DH-3 (13), AG145 (5) and AG95 (5).
Packages declare generic BSD but no accompanying licence/copyright file was
found; explicit geometry terms remain unresolved. AG145→AG-105-145 and
AG95→AG-160-95 exact retail mapping also remains unverified. For AG145 the valid
entry is `dh_robotics_ag145_gripper.urdf.xacro`; the sibling plain URDF references
a different unresolved package. All three have coupled mimic joints; do not
expose each as an independent actuator.

No published queue rows matched Schunk, Zimmer or Weiss. Schunk's GPLv3
`schunk_mechatronic_gripper_assets@3d03e379c1041c6310f0f11ec5c75cc442c48f37`
is a future lead, not an existing listing import. Legacy Robotiq FT300 geometry
at `ros-industrial/robotiq@45196f6558fe8ba9d89bc8a105396c68c3e7e892` does not
establish equivalence to FT 300-S. Missing Hand-E-gripper versus live Hand-E is
undergoing a live-record exact-identity check before any reuse or reconciliation.
GitHub rate limiting curtailed further discovery; this is not an exhaustive
manufacturer-wide result.

#### Hand-E live-record reconciliation

Live `robotiq-hand-e` (`679857db-d5d5-4db8-9692-6fe302a94ae4`) already has model
`ec88d13b2fd2`, the explicitly labelled standard 50-mm maker description.
`robotiq-hand-e-gripper` (`09355843-6c24-4b8d-9101-bc1b7edc41b1`) has no model row.
The latter's 30 kg claim comes from vacuum/palletizing sources, and its active
DoF quote describes “2-Finger”, not two independent actuators. Narrow retirement
of those unsupported facts is complete: rows 5366 (30 kg) and 5368 (2 active DoF)
were retired through `curate.py` and verified live. Original history is retained;
replacement values were not guessed. Persistent correction:
`data/pipeline/data/curated/robotiq-hand-e-gripper.json`.

These are probably duplicate product records, not evidence of two distinct
Hand-E SKUs. Canonical-record reconciliation or reviewed-model reuse remains to
be decided after fixing contaminated facts. An absent revision name alone does
not prove a mismatch. No merge, redirect, photo removal or model reassignment
has been performed. The editorial ROS-release listing photo is not hardware
revision evidence.

Existing `data/pipeline/merge_dupes.py:merge_robot(keeper, duplicate)` archives
the duplicate and creates a redirect, but is nontransactional and can copy the
duplicate photo into a keeper without one. Its PATCH helper swallows failures
and the dry run does not inspect transfers. It was not run for this pair:
the known editorial photo must not be propagated, and a partially applied merge
would damage record integrity. Reconciliation remains separate from conversions.

### ABB branch and pull-request audit

`registry/abb-source-audit-2026-12-04.json` retains the exact repository scope
and 23 listing-level findings. The corrected IRB 2600 12/1.85 candidate passed
independent visual and evidence reviews. Its licence notice is deployed
(`dpl_Fs9TkmGf5kLextSYcW5DtpgzhEWW`); version `d0de26498003` is published
and passed the public-page, GLB and release-image smoke checks. Coverage is
now 214 live models within the 2,142 tracked published listings.
Twenty-one other pending listings now record bounded incomplete source audits.
The existing dual-arm YuMi geometry-rights hold remains unchanged.
No matching entry in these branch/PR trees is not proof that no usable CAD
exists elsewhere.

### RoboMaster review outcome

Both static builds passed technical checks; 290 toolkit tests passed. Explicit
`explode=0` now removes the explode mode, and motion-filter notes no longer
invent a mechanical reason for excluded animation. The manifests retain orbit
and part identification only, with no animated joints.

Independent evidence reviews held both packages because mesh authorship and
coverage by the repository-root MIT grant remain unverified. This is an
unresolved rights question, not proof of infringement. Measurement-pose
differences remain disclosed. EP Core's collected references were unsuitable,
so its visual comparison also remains incomplete. Neither model was published.
After review, stale visitor text suggesting an enabled explode control was
corrected and both packages rebuilt; saved review records describe the earlier
text. No unchanged-evidence retry or additional outreach was made.

### Bittle shared-body candidate — held

All 87 source meshes converted and passed technical checks. Independent review
did not resolve the scope of MIT permission for those exact meshes alongside
Petoi's separate noncommercial geometry terms. Maker statements establish a
shared Bittle/Bittle X body, but the reviewer also held exact V2 identity.
Visual review requires replacing the inaccurate single `body` label covering
the head and legs. No model was published.

The reviewer additionally marked zero animation versus nine powered joints as
a failure despite the explicit static-only limitation. Static exterior models
are authorized; zero animated joints must not be interpreted as zero hardware
DoF. This discrepancy does not resolve or bypass the independent rights and
identity holds. No unchanged-evidence retry was launched.

### Static-model review criterion correction

The first PL80/SG400 evidence reviews treated zero animated joints as a failure
despite explicitly disclosed static presentation and correct physical-axis
counts. SG650's reviewer correctly distinguished the two. Review protocol 5
now requires checking source/hardware DoF separately from displayed animation,
matching the owner's approved static-exterior scope. Misstated hardware DoF,
source contradictions and falsely advertised articulation still fail.
Publication gates were not bypassed; earlier-protocol reviews do not count for
new publication decisions. All three candidates are being independently
reviewed again. SG650's caveat was also corrected: the upstream reviewer
questioned SG400's base-frame offset, not SG650's.

### Yaskawa static exteriors published

All three passed fresh protocol-5 visual/evidence reviews, all publication
gates, and public-page/GLB/preview/front-image smoke checks:

- PL80: `e9c03e14cf60`
- SG400: `afe8366902e7`
- SG650: `c5d1c6f85a0b`

The first publication attempt deferred on site latency; one bounded retry
succeeded without relaxing the health guard. Full Apache notices deployed as
site commit `22a5898`, deployment `dpl_CTsSedRRPqD2yPxQb4GSMdkie7rn`.
All 290 tests pass. Tracked coverage is now **217 live / 2,142 listings**;
this is an update within the tracked scope, not a new whole-database census.
Each model is explicitly static, with physical axis count retained separately.

### FANUC CRX-25iA published — 6 December

Official maker mapping establishes CRX-30iA URDF as the official CRX-25iA
description, not a guessed variant substitution. Package-wide Apache-2.0
coverage was confirmed without inventing a per-mesh notice requirement.
Both protocol-5 reviews passed; version `ce4b244307ec` passed all gates and
was published by the parent session with successful smoke checks.

Site notice commit `f62d55a`, deployment `dpl_6maDGtyuvbtxycT36d5JJasGDm8y`,
is READY and production-aliased; the live licence file returned HTTP 200 and
matched the committed file byte-for-byte. Download README now links the exact
published version using `readmes.page(..., state.version(key))`.

Tracked coverage is **218 / 2,142**. Fresh read-only paginated database
reconciliation at 2026-12-06T10:38:24Z independently found **218 published model
rows with GLBs on 218 distinct published listings / 2,142 published listings**,
with no additions/removals relative to the tracked listing set.
Release details: `registry/fanuc-crx-25ia-release-2026-12-06.json`.

The earlier five-arm bounded audit is retained in
`registry/source-audit-2026-12-06-five-arms.json`. TM25S, RB6-920, HCR-14 and
Diana 7 remain unresolved source leads, with their existing queue states
preserved. Those inspected routes do not establish worldwide source absence.
