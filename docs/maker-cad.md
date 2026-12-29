# Views built from a maker's public CAD file (class `maker-cad`)

Decision of 24 Dec 2026 (`data/DECISIONS.md`, "Collect everything, publish, then show the maker").

A 3D view built from a file the maker itself published (its own site or account) goes live without a
licence file. It names the maker, links to the source page, and is then shown to the maker (GRI#17 notice
pipeline). If the maker says no, the view is removed within one working day (`takedown`, below).

What is different from the open-licence models:

| | open-licence model | `maker-cad` view |
|---|---|---|
| licence | the maker's open licence, shown in `/licenses/3d-models.txt` | none: `LicenseRef-Maker-Public-CAD`, never "CC BY" |
| download / open data | GLB free to download | never offered; the original file is not offered either |
| public GitHub `robot-models` | package, review files, README row | never: excluded in `.git/info/exclude`, skipped by readmes/licences/monitor |
| publication | automatic when all gates pass | gates A-H **and** an explicit `approve`; never from nightly/worker without it |
| page | credit + GitHub link + licence link | credit + link to the maker's source page |

Never published at all (rights status `blocked`): files whose own text forbids commercial use or changes,
files marked confidential, models by independent artists or on artist sites (GrabCAD, Sketchfab, CGTrader ...).

## The maker's website terms come first

Before the first build from a maker's website, open its terms of use. If they forbid copies, changes or commercial use without
written consent, add the maker to `SITE_TERMS` in `catalog_private.py` (blocks approval) and to `TERMS` in
`data/pipeline/source_files/gather.py` (marks the files `private`), and ask for permission. A STEP file can also carry its own
marking: `facts.json` lists any restriction wording found inside it. Files in a maker's public GitHub account are judged by the
repository's licence, not by the website terms.

When several files fit one listing, a person picks: `~/.local/share/gri-models/maker-cad/choices.json` (file, member, reason).
Look inside first: for two DH-Robotics grippers the maker's STEP file is only the mounting flange.

## Building

Catalog entries live in `catalog_private.py` (untracked; `catalog.py` extends `CATALOG` with it when present):

```python
{'gri': 'rokae-nb12h', 'cat': 'industrial-arm', 'src': 'file:/Users/.../nb12h.zip', 'access': 'maker-cad',
 'maker': 'Rokae', 'source_page': 'https://...', 'source_file_url': 'https://...', 'retrieved': '2026-12-24',
 'maker_licence': 'none stated', 'fidelity': {...}, 'variant': 'NB12h',
 'opts': {'step': {'unit_scale': 1, 'drop': [{'match': 'cable', 'why': '...'}], 'colours': {'^Base': [r, g, b, 1]}},
          'size_check': {'figure_mm': 1473, 'spec': 'reach_mm', 'measure': 'max', 'how': 'reach is not the extent: ...'}}}
```

`gri_models/importers/step.py` reads the STEP assembly with Open CASCADE (`cascadio`), one body per named
solid, no joints (a static view with parts). It removes only what a visitor never sees or what is not
hardware, and records each removal in the package notes: fasteners and pins by name, working envelopes
(by name or a body several times larger than the rest), enclosed parts (no line of sight to the outside),
and entries listed in `drop`. Nothing is repaired or moved. Joints move only if axes and limits are
documented; otherwise the view stays static.

Checks that stay: exact model; size within 3 % of the maker's figure (`size-vs-maker`, blocking, cross-checked
against the live figure in the GRI database); independent visual and evidence review (criterion
`maker_source` replaces the licence criteria); when in doubt, do not publish.

## Approval, promise robots, takedown

```
python -m gri_models.maker_cad status
python -m gri_models.maker_cad approve <key>... --by julien|director|maker --note "..."
python -m gri_models.maker_cad takedown <listing-slug> --reason "maker said no" [--dry]
```

* Entries with `promise_hold` (written promise of 2 Dec 2026: JAKA, AUBO, EngineAI, Galaxea R1, Fourier,
  Kawasaki, Universal Robots UR15/UR20/UR30/UR10g/UR17g/UR18g) are built as private previews only and
  cannot be approved except `--by maker` or `--by julien`.
* `takedown` withdraws the view on the site, refreshes it, deletes the stored GLB versions and previews,
  records the reason in `~/.local/share/gri-models/maker-cad/takedowns.jsonl`, removes the approval and
  forbids republishing without a new decision. `--dry` shows what would happen.
