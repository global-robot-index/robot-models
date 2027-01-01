"""Write the website's third-party licence file from the built packages.

Usage: .venv/bin/python -m gri_models.licenses [out]
       (default: $GRI_WEBSITE/public/licenses/3d-models.txt; GRI_WEBSITE defaults to ~/Projects/GRI/site)

One section per source licence (same repository + same licence text), listing the GRI models
that use it, followed by the licence text exactly as shipped in robots/<slug>/LICENSE.
"""
import json
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from . import WEBSITE
OUT = WEBSITE / 'public' / 'licenses' / '3d-models.txt'
BAR = '=' * 66
# modification notice (e.g. Apache-2.0 4(b), OpenAtom Open Hardware Licence 3.1(3))
CHANGES = ('Changes: modified by Global Robot Index - converted to glTF (GLB), meshes simplified and '
           'compressed, colours taken from the source materials, shown in a documented joint pose, '
           'links grouped (and in a few models split, or tiny construction shapes removed) for the 3D viewer.')


def lists_model(text: str, key: str) -> bool:
    """Only an exact model on a generated attribution line counts, never a sibling or a URL."""
    return any(key in line.removeprefix('Used for: ').split(', ')
               for line in text.splitlines() if line.startswith('Used for: '))


def render_section(source, url, slugs, text):
    """Lines of one licence section; the file is these lines joined by newlines."""
    return [BAR, f'{source}  ({url})', 'Used for: ' + ', '.join(slugs), CHANGES, BAR,
            text or '(licence text not found)', '']


def sections():
    groups = OrderedDict()
    for mf in sorted((ROOT / 'robots').glob('*/manifest.json')):
        m = json.loads(mf.read_text())
        if (m['verification']['status'] != 'auto-checked' or m.get('access')
                or (m.get('provenance') or {}).get('origin') == 'photo-illustration'):
            continue  # private view-only packages are not open data
        lic = mf.parent / 'LICENSE'
        text = lic.read_text(errors='replace').strip() if lic.exists() else ''
        repo = m['provenance'].get('repository') or m.get('source_url')
        name = m['source'].split(' / ')[0]
        if 'mujoco_menagerie' in (repo or ''):  # Menagerie licences differ per folder
            name, repo = m['source'], m.get('source_url')
        for p in m['provenance'].get('packages', []):  # geometry from another repository, e.g. grippers
            name += ' + ' + p['repository'].split('github.com/')[-1]
            repo = f"{repo} + {p['repository']}"
        key = (name, repo, text)
        groups.setdefault(key, []).append(m['slug'])
    return groups


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    parts = [
        'Global Robot Index - third-party 3D model licences',
        '3D models are converted from public engineering descriptions: MuJoCo Menagerie',
        '(https://github.com/google-deepmind/mujoco_menagerie), robot_descriptions.py and the',
        "manufacturers' own repositories. Each model keeps its original licence, reproduced below.",
        'Conversion (format, simplification, compression) by Global Robot Index (gri-models).',
        '',
    ]
    for (source, url, text), slugs in sections().items():
        parts += render_section(source, url, slugs, text)
    out.write_text('\n'.join(parts) + '\n')
    print(f'{out}: {len(sections())} sections')


if __name__ == '__main__':
    main()
