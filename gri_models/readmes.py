"""One GitHub page per package: robots/<key>/README.md, plus the index robots/README.md.

  python -m gri_models.readmes            writes every page from the built manifests

Global Robot Index links each 3D model on its site to this page, so the page credits the original
authors in full: who made the geometry, the repository, the exact commit and file, the licence and its
notices (LICENSE in the same folder), any geometry taken from a second repository, and every change GRI
made. The robot's name comes from GRI's database when it is reachable, otherwise from the package key.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROBOTS = ROOT / 'robots'
SITE = 'https://globalrobotindex.com'
FOOTER = 'Part of [GRI robot-models]'
ORIGIN = {
    'maker': "the manufacturer's own model files",
    'lab': 'a research lab model',
    'community': 'a community model',
}
FORMAT = {'mjcf': 'MJCF', 'urdf': 'URDF', 'xacro': 'Xacro', 'sdf': 'SDF', 'mesh': 'mesh files',
          'usd': 'OpenUSD', 'step': 'STEP'}


MAKERS: dict[str, tuple[str, str]] = {}   # listing -> (maker's address on GRI, maker's name), filled by _names


def _names(slugs: list[str]) -> dict[str, str]:
    try:
        from .sources import gri_db
        rows = gri_db.rest_all('robots?select=slug,name_en,companies(slug,name_en,short_name)&slug=in.(%s)'
                               % ','.join(slugs))
    except Exception:
        return {}
    out = {}
    for r in rows:
        c = r.get('companies') or {}
        maker = c.get('short_name') or c.get('name_en') or ''
        name = r.get('name_en') or r['slug']
        if c.get('slug'):
            MAKERS[r['slug']] = (c['slug'], maker)
        out[r['slug']] = name if maker and name.lower().startswith(maker.lower()) else f'{maker} {name}'.strip()
    return out


def _live() -> dict[str, str]:
    """Live version per package key: from the database, else from registry/status.json (which is only as new as its last run)."""
    try:
        from .sources import gri_db
        rows = gri_db.rest_all('asset_states?select=key,version&kind=in.(model,assembly)&stage=eq.published&order=key')
        if rows:
            return {r['key']: r['version'] for r in rows}
    except Exception:
        pass
    p = ROOT / 'registry' / 'status.json'
    if not p.exists():
        return {}
    return {r['key']: (r.get('live') or {}).get('version') for r in json.loads(p.read_text())['packages']
            if (r.get('live') or {}).get('version')}


def _repo(url: str) -> str:
    return url.removeprefix('https://github.com/').removeprefix('https://huggingface.co/datasets/').removesuffix('.git')


def _at(url: str, commit: str, path: str = '', kind: str = 'tree') -> str:
    if 'github.com' not in url and not url.startswith('https://huggingface.co/datasets/'):
        return url
    return f'{url.removesuffix(".git")}/{kind}/{commit}/{path}'.rstrip('/')


def page(key: str, m: dict, name: str, live: str | None) -> str:
    p = m.get('provenance') or {}
    lic = m.get('license_info') or {}
    slug = m.get('robot') or m.get('slug') or key
    repo, commit, file = p.get('repository') or '', p.get('commit') or '', p.get('file') or ''
    title = f'{name} 3D model' + (', configurator version' if m.get('asset') else '')
    robot_page = f'{SITE}/en/robots/{slug}'
    L = [f'# {title}', '']
    L.append(f'**Model shown:** {m.get("variant") or name}  ')
    if m.get('asset'):
        L.append(f'An add-on version shown in the official configurator on [{name} on Global Robot Index]'
                 f'({robot_page}#configure) for: {", ".join(o.replace("edition:", "edition ") for o in m.get("options") or []) or "the base edition"}.')
    else:
        L.append(f'Interactive 3D, specs and sources: [{name} on Global Robot Index]({robot_page}#model3d).' if live else
                 f'Specs, photos and sources: [{name} on Global Robot Index]({robot_page}).')
    see = [f'[中文页面]({SITE}/zh/robots/{slug})']
    if slug in MAKERS:
        see.append(f'[all {MAKERS[slug][1]} robots]({SITE}/en/companies/{MAKERS[slug][0]})')
    L[-1] += f'  \nSee also: {" · ".join([*see, f"[all 3D models]({SITE}/en/3d-models)"])}.'
    L += ['', '## Original source (credit)', '', '| | |', '|---|---|']
    L.append(f'| Geometry by | {p.get("author") or "—"} |')
    L.append(f'| Published as | {ORIGIN.get(p.get("origin") or "", p.get("origin") or "—")} |')
    if repo and p.get('archive_sha256') == commit:
        L.append(f'| Original download | [{file}]({repo}) (pinned by SHA-256) |')
    elif repo:
        L.append(f'| Repository | [{_repo(repo)}]({repo.removesuffix(".git")}) at commit '
                 f'[`{commit[:12]}`]({_at(repo, commit)}) |')
    if file and p.get('archive_sha256') != commit:
        L.append(f'| File | [`{file}`]({_at(repo, commit, file, "blob")}) ({FORMAT.get(p.get("format") or "", p.get("format") or "")}) |')
    if p.get('archive_member'):
        L.append(f'| Member | `{p["archive_member"]}` (archive SHA-256 `{p["archive_sha256"]}`) |')
    for x in p.get('packages') or []:
        L.append(f'| Also uses | `{x["name"]}` from [{_repo(x["repository"])}]({_at(x["repository"], x["commit"], x.get("path") or "")}) '
                 f'at `{x["commit"][:12]}` ({x.get("license") or "licence in LICENSE"}) |')
    L.append(f'| Licence | {lic.get("spdx") or "—"}: full text and every notice in [LICENSE](LICENSE) |')
    L += ['', 'All credit for the geometry goes to the authors above. If you reuse this model, keep the '
          '[LICENSE](LICENSE) file with it.', '']
    L += ['## What Global Robot Index changed', '']
    L.append('- Converted to one compressed glTF file (GLB): meshes simplified and compressed, colours taken '
             'from the source materials.')
    L.append(f'- Links grouped into {len(m.get("parts") or [])} component groups '
             f'({", ".join(x["part"] for x in m.get("parts") or [])}) for the 3D viewer; '
             f'{len(m.get("joints") or [])} documented joints kept.')
    for n in p.get('import_notes') or []:
        L.append(f'- {n[0].upper() + n[1:]}')
    if m.get('explode_note'):
        L.append(f'- Exploded view: {m["explode_note"]}')
    lims = [x.get('en') for x in m.get('limitations') or [] if x.get('en')]
    if lims:
        L += ['', '**Known limitations:** ' + ' '.join(lims)]
    model = m.get('model') or {}
    L += ['', '## Package', '']
    L.append(f'- [`manifest.json`](manifest.json): parts, joints, explode directions, source, licence and checks.')
    if live:
        L.append(f'- `model.glb` (not stored in git): [download the live file]({SITE}/models/{key}--{live}.glb) '
                 f'(version `{live}`), or rebuild it with `python -m gri_models.build ={key}`.')
    else:
        L.append(f'- `model.glb` (not stored in git): rebuild it with `python -m gri_models.build ={key}`.')
    if lic.get('spdx') == 'GPL-3.0':
        source = m.get('corresponding_source') or {}
        if source.get('url'):
            L.append(f'- Converted geometry is GPL-3.0: [download corresponding source]({source["url"]}) '
                     f'(SHA256 `{source.get("sha256")}`). Retain [LICENSE](LICENSE) and all notices. '
                     'The converter toolkit remains Apache-2.0.')
    L.append(f'- Size: {m.get("height_m")} m tall, {model.get("faces") or m.get("faces")} triangles, '
             f'{round((m.get("bytes") or 0) / 1024)} KB.')
    fid = m.get('fidelity') or {}
    L.append(f'- Fidelity: level {fid.get("level")}, {(fid.get("label") or "").lower()}.')
    L.append(f'- Independent review records: [`review/{key}/`](../../review/{key}/).')
    L += ['', '---', f'Part of [GRI robot-models](../../README.md), the open-source 3D library behind '
          f'[Global Robot Index]({SITE}).', '']
    return '\n'.join(L)


def _showcase(m: dict, key: str, live: str | None) -> str:
    page = f'{SITE}/en/robots/{m.get("robot") or m.get("slug") or key}'
    if m.get('asset'):
        return f'[configurator]({page}#configure)' if live else f'[robot page]({page})'
    return f'[3D view]({page}#model3d)' if live else f'[robot page]({page})'


def index(rows: list[tuple[str, dict, str, str | None]]) -> str:
    L = ['# Robot 3D models', '',
         f'{len(rows)} packages. Each folder credits its original source in full and holds the licence notices. '
         f'The interactive models are on [Global Robot Index]({SITE}/en/3d-models).', '',
         '| Robot | Model shown | Original source | Licence | Live on GRI |', '|---|---|---|---|---|']
    for key, m, name, live in sorted(rows, key=lambda x: x[2].lower()):
        p = m.get('provenance') or {}
        repo = p.get('repository') or ''
        src = f'[{_repo(repo)}]({repo.removesuffix(".git")})' if repo else '—'
        variant = (m.get('variant') or '').replace('|', '/')
        L.append(f'| [{name}]({key}/) | {variant} | {src} | {(m.get("license_info") or {}).get("spdx") or "—"} '
                 f'| {_showcase(m, key, live)} |')
    return '\n'.join(L) + '\n'


def main() -> None:
    keys = sorted(d.name for d in ROBOTS.iterdir() if (d / 'manifest.json').exists())
    mans = {k: json.loads((ROBOTS / k / 'manifest.json').read_text()) for k in keys}
    # Private view-only packages must not appear in the public index or get a download link.
    mans = {k: m for k, m in mans.items() if not m.get('access')
            and (m.get('provenance') or {}).get('origin') != 'photo-illustration'}
    names = _names(sorted({m.get('robot') or m.get('slug') or k for k, m in mans.items()}))
    live = _live()
    rows = []
    for k, m in mans.items():
        slug = m.get('robot') or m.get('slug') or k
        name = names.get(slug, slug)
        f = ROBOTS / k / 'README.md'
        old = f.read_text() if f.exists() else ''
        if old and FOOTER not in old:   # a note written by hand (a candidate): keep it, only make sure it links to the robot
            link = f'{SITE}/en/robots/{slug}'
            if link not in old:
                f.write_text(old.rstrip() + f'\n\n---\nSpecs, photos and sources of the robot: [{name} on Global Robot Index]({link}).\n')
        else:
            f.write_text(page(k, m, name, live.get(k)))
        rows.append((k, m, name, live.get(k)))
    (ROBOTS / 'README.md').write_text(index(rows))
    print(f'{len(rows)} package pages written')


if __name__ == '__main__':
    main()
