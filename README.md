# GRI robot-models

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24685792.svg)](https://doi.org/10.5281/zenodo.24685792)

**Web-ready 3D models of real robots, built from the files their makers publish.**

This is the toolkit and model library behind the 3D viewer, exploded view, joint motion and
configurators of [Global Robot Index](https://globalrobotindex.com), the independent index of
robots and robot components. Browse every live model, with its source and licence, at
**[globalrobotindex.com/en/3d-models](https://globalrobotindex.com/en/3d-models)**.

It turns published robot descriptions (URDF, MJCF, Xacro, meshes) into one compressed glTF
(GLB) per robot, with real component boundaries, documented joints and a manifest recording
where every part came from, under which licence, and who checked it.

- **265 packages** from **70 source repositories**: 243 robots and components (89 cobots, 63 industrial
  arms, 24 hands, 20 humanoids, 15 quadrupeds, 6 mobile robots, 6 lidars, 5 mobile manipulators and others)
  and 22 add-on versions such as hands, grippers and editions for configurators. The
  [list of all packages](robots/README.md) links each one to its robot's page.
- Most come from the makers' own repositories (Unitree, KUKA, FANUC, Doosan, Franka, Rainbow
  Robotics, Yaskawa, AgiBot, Deep Robotics, UBTECH, ...), the rest from
  [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie),
  [robot_descriptions](https://github.com/robot-descriptions/robot_descriptions.py) and
  ROS-Industrial.
- No drawn, reconstructed or AI-generated geometry. Nothing is invented: a model shows what the
  source files contain, and known gaps are written down as limitations.

See it working: the [Unitree G1](https://globalrobotindex.com/en/robots/unitree-g1#model3d)
(3D viewer and configurator), the [Franka Research 3](https://globalrobotindex.com/en/robots/franka-robotics-franka-research-3#model3d)
with its end effectors, or the [Deep Robotics DR02](https://globalrobotindex.com/en/robots/deep-robotics-dr02#model3d)
and DR02 Pro.

## Quick start

Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js (for gltfpack) and git. Some makers keep
meshes in Git LFS (`brew install git-lfs`).

```bash
git clone https://github.com/global-robot-index/robot-models.git && cd robot-models
uv venv --python 3.12 .venv && uv pip install -p .venv -r requirements.txt
npm install                                            # gltfpack (mesh compression)
.venv/bin/python -m pytest                             # offline tests
.venv/bin/python -m gri_models.build "=universal-robots-ur5e" --no-render
```

The last command fetches MuJoCo Menagerie at its pinned commit and writes
`robots/universal-robots-ur5e/model.glb` plus its `manifest.json` and `LICENSE`. A clean checkout
rebuilds the published files byte for byte (checked for UR5e, Unitree B2 and Doosan M1013).

`build` takes a comma-separated filter: `=key` for one package, or substrings of the key or
source (`doosan`, `git:`, `menagerie:`). Without `--no-render` it also writes a CPU-rendered
`preview.png`.

For `simready:` sources, download the Hugging Face **dataset** at the commit in `catalog.py`
into `$GRI_HF_DATASETS/hf__datasets__<owner>__<dataset>`, preserving its package directory
and hidden `.metadata` directory. The importer checks the manifest hash, licence and every
file in the bill of materials before reading the OpenUSD stage. It imports visible meshes
in the authored pose, excluding collision guides.

## What a package contains

| File | What |
|---|---|
| `model.glb` | one node per component, y-up, metres, feet on the ground, meshopt-compressed, about 0.2-1.3 MB |
| `manifest.json` | components and their groups (arm, wrist, hand ...), joints with axes and limits, explode vectors, rest pose, variant, limitations, source repository + commit + file, licence, conversion notes, verification |
| `LICENSE` | the source repository's licence text, unchanged |

The format is specified in [`spec/gri-robot-package.md`](spec/gri-robot-package.md).

## Add a robot

1. Find an official or engineering description and check that it is the exact model and
   variant ([`docs/sources.md`](docs/sources.md)).
2. Check the licence of the **meshes**, not only the code ([`docs/licensing.md`](docs/licensing.md)).
   No licence, non-commercial or unclear terms mean the model is held.
3. Add an entry to [`catalog.py`](catalog.py) (slug, category, pinned source, variant, origin,
   options such as rest pose `cfg` or part groups `parts`).
4. Build it and look at the preview. Open a pull request.

## How Global Robot Index uses it

On GRI, a package goes live only after automatic checks and two separate AI reviewers (a
visual reviewer comparing renders with real photos, and an evidence reviewer checking source
files, licence and specs) have passed it on that exact version; publication runs in small
batches with live checks and rollback
([`docs/review-and-publication.md`](docs/review-and-publication.md)). The review records are in
`review/`. Those steps need GRI's database; building packages does not.

## Layout

| Path | What |
|---|---|
| `gri_models/importers/` | MJCF, URDF, Xacro and mesh importers -> common `RobotIR` |
| `gri_models/processing/` | normalise, component groups, mesh splitting, explode vectors, GLB export, validation, preview |
| `gri_models/sources/` | resolve and pin sources, inventory of candidate models |
| `gri_models/review/` | evidence packets, reviewers, gates, configurator review, publication |
| `catalog.py` | every package, with its source and options |
| `robots/<slug>/` | one page per model crediting its original source (README), manifest and licences (GLB files are built, not committed); index in [robots/README.md](robots/README.md) |
| `docs/` | architecture, sources and coverage, licensing, review, contribution |

## Licences and credit

- **Code**: [Apache License 2.0](LICENSE).
- **Data written by GRI** (manifests' GRI fields, review records, inventory, docs):
  [CC BY 4.0](LICENSE-DATA.md).
- **Robot geometry**: not ours. Each model keeps its maker's or publisher's licence
  (`robots/<slug>/LICENSE`); keep those notices when you redistribute it. All are listed in
  [globalrobotindex.com/licenses/3d-models.txt](https://globalrobotindex.com/licenses/3d-models.txt).

If this saves you time, please credit **Global Robot Index (globalrobotindex.com)**, ideally
with a link to the robot's page, and cite it with [`CITATION.cff`](CITATION.cff) or its DOI
[10.5281/zenodo.24685792](https://doi.org/10.5281/zenodo.24685792) (always the latest release). You can also
embed the live viewer on your site: every robot page has an "Embed 3D model" snippet.

Robot makers: if your robot is missing or a model needs correcting, open an issue or write to
julien@globalrobotindex.com.
