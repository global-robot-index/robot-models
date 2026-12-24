# Licensing and provenance

## Policy (`gri_models/policy.py`)

| Status | Licences | What happens |
|---|---|---|
| allowed | Apache-2.0, MIT, BSD-2/3-Clause, Clear BSD, CC-BY-4.0, CC0, Zlib, BSL-1.0, ISC, MPL-2.0, Mulan PSL v2, OpenAtom Open Hardware Licence 1.0 | build + host with attribution |
| share-alike | CC-BY-SA | host, the derived GLB carries the same licence |
| review | GPL/LGPL, NASA, "UR Terms for Graphical Documentation", unknown, **no licence file** | build stops; a person decides (no licence = held until the owner gives written permission) |
| blocked | anything NC (non-commercial), ND (no derivatives), proprietary | never hosted |

Exception (24 Dec 2026): a file the maker itself published, with no licence stated, is built as a
credit-and-link view, never as an open model: see `docs/maker-cad.md`.

Mulan PSL v2 (AgiBot, 29 Nov 2026): permissive. Section 4 allows redistribution of the
original or modified work provided a copy of the licence is kept and the copyright, patent,
trademark and disclaimer statements are retained; section 3 grants no trademark rights; the
Chinese text prevails. We comply by reproducing the full licence text with the AgiBot
attribution in `public/licenses/3d-models.txt` and by not using AgiBot marks beyond naming the
product.

OpenAtom Open Hardware Licence 1.0 (UBTECH Walker TienKung, 29 Nov 2026; no SPDX id, recorded as
`OpenAtom-OHL-1.0`): permissive. Section 2.1 grants a perpetual, worldwide, royalty-free licence to
use, reproduce, modify, sublicense and distribute the hardware source and its modifications.
Section 3.1 conditions: give recipients a copy of the licence (3.2: a URL that stays reachable for
three years is enough), keep the copyright, patent, trademark and attribution notices, and add a
prominent notice that the files were modified. No source-disclosure or share-alike clause; no
trademark licence (4.1). We comply with the full text in `public/licenses/3d-models.txt` (linked
from every robot page) and its per-source "Changes" line, which states the modifications.

Rules:

- The licence must cover the **meshes**. Many ROS repos are BSD for code while the meshes come
  from a maker's CAD under other terms; when a repo has REUSE-style `LICENSES/`, the catalog
  names the exact file (`license_file`).
- A repository without a licence file is "all rights reserved", even when public.
- Geometry pulled from a second repository (a xacro package such as `robotiq_description` used
  for the grippers of a Kinova Gen3 assembly) must be licence-clean as well. The build records it
  in `provenance.packages` (repository, commit, path, licence, notice files), appends every notice
  file from that repository's root down to the package folder to the package LICENSE, and the
  website licence file lists such models in a combined section (e.g. "ros2_kortex + robotiq-ros").
- Exception, a **declared licence**: the owner states one exact SPDX licence in the repository's
  own manifests (every `package.xml` `<license>` tag of the packages we use, or the README) but
  ships no licence file. This counts as a licence grant (Yaskawa `motoman_ros2_support_packages`:
  40 `package.xml` files say `BSD-3-Clause`). The catalog records the statements in
  `declared_license`; the build writes a licence file that says what was declared and where, then
  the standard text (`gri_models/license_texts/`). Not enough: `TODO` tags (FAIRINO, JAKA),
  unversioned names such as `BSD` (AUBO), or a licence declared only by a third party.
  Community repositories that hold the descriptions on behalf of a project (ROS-Industrial `abb`:
  every `package.xml` says `Apache-2.0`, the README shows the same badge) count the same way, and
  the package is labelled origin "community", not "maker".
- When statements conflict, the owner's licence file wins only if the owner's own history shows
  it is the newer decision. Shadow Robot relicensed `sr_common` from GPL-2.0 to BSD-3-Clause in
  September 2022 (commit `bda95932` replaced `LICENSE`, the xacros carry BSD headers); the old
  unversioned `GPL` tag left in `sr_description/package.xml` does not override that. Without
  such evidence the package is held.
- An unedited exporter template (the SolidWorks URDF exporter writes a `package.xml` with author
  `TODO`, maintainer `TODO@email.com` and `<license>BSD</license>`) is probably not a decision by the
  owner, but we do not overrule the independent evidence reviewer on it: the catalog lists the
  template as a claim, and if the reviewer still cannot settle the licence the package is held and
  the maker is asked (LinkerBot O30, 30 Nov 2026: root `LICENSE` Apache-2.0, template `package.xml`
  in the O30 folder, two reviews uncertain).
- Community copies of a maker's model (e.g. a lab re-upload) inherit the maker's terms; if those
  are unknown, the package is held.
- Converting to GLB, simplifying and recolouring is an adaptation: the package keeps the original
  licence text (`robots/<slug>/LICENSE`) and attribution; the website lists every source licence
  at `/licenses/3d-models.txt` and on each robot page.

## Provenance in every manifest

```json
"provenance": {
  "repository": "https://github.com/unitreerobotics/unitree_ros",
  "commit": "ed3803887b2690d445b534084df0c50d7507d76a",
  "file": "robots/g1_description/g1_29dof_rev_1_0.urdf",
  "format": "urdf", "author": "Unitree Robotics", "origin": "maker",
  "converted": {"tool": "gri-models 0.1.0", "at": "…"},
  "ai": {"used": false},
  "import_notes": []
},
"license_info": {"spdx": "BSD-3-Clause", "status": "allowed", "file": "LICENSE", "attribution": "…"},
"verification": {"status": "auto-checked", "checks": […], "reviewed_by": null, "reviewed_at": null}
```

`origin`: `maker` (published by the manufacturer), `lab` (curated engineering model, e.g.
Menagerie), `community` (third party). The website shows the origin and whether a person
reviewed the model ("Reviewed by GRI" vs "Automatically checked, not yet reviewed").
