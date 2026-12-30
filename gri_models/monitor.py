"""Upstream monitoring: has anything changed in the repositories our packages were built from?

    python -m gri_models.monitor [--no-jobs] [--no-coverage]

For every (repository, commit) used by a built package (manifest provenance), compares the pinned
commit with the default-branch head (git ls-remote) and, when they differ, asks the GitHub compare API
which files changed. A change under the package's source folder files one 'discover' job per
repository (key 'upstream:<owner>/<repo>') for the production agent: updating a pin is a catalog
change, and the new build goes through the full review before it can replace the published version.
Writes registry/upstream.json. Then refreshes registry/inventory.json against the current GRI robots
and files 'robot:<slug>' discover jobs for robots with an unused licence-clean description.
Finally checks the licence and permission requests in registry/permissions.json for answers.
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTAINERS = {'robots', 'unitree_robots', 'urdfs', 'python', 'diff_robot_data'}
GENERIC = {'urdf', 'mjcf', 'xml', 'meshes', 'robot', 'model', 'models', 'description'}
# Program code cannot change a model's geometry, joints or licence (Leju's repository
# filed a job for two .pyc files, 30 Nov 2026). Configuration files (.yaml) still count.
CODE = ('.pyc', '.py', '.c', '.cc', '.cpp', '.h', '.hpp', '.js', '.ts', '.sh', '.cmake', '.ipynb')


def relevant(file: str) -> bool:
    name = file.rsplit('/', 1)[-1]
    return not (file.endswith(CODE) or name == 'CMakeLists.txt' or file.startswith('.github/'))


def folder(file: str) -> str:
    """Source folder that matters for a package: up to the first non-container directory."""
    parts = file.split('/')[:-1]
    out = []
    for p in parts:
        out.append(p)
        if p not in CONTAINERS:
            break
    if not out or out[-1] in GENERIC:
        return ''
    return '/'.join(out) + '/'


def head(repo: str) -> str | None:
    r = subprocess.run(['git', 'ls-remote', repo, 'HEAD'], capture_output=True, text=True, timeout=60)
    return r.stdout.split()[0] if r.returncode == 0 and r.stdout else None


def changed_files(repo: str, base: str, new: str) -> list[str] | None:
    owner_repo = repo.removeprefix('https://github.com/').removesuffix('.git')
    req = urllib.request.Request(f'https://api.github.com/repos/{owner_repo}/compare/{base}...{new}',
                                 headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'gri-robot-models'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return [f['filename'] for f in json.load(r).get('files', [])]
    except Exception:  # noqa: BLE001 - rate limit or force-push: report the change without file list
        return None


def coverage(file_jobs: bool) -> None:
    """New GRI robots or new upstream descriptions: refresh the inventory and file one 'discover' job
    per GRI robot that has a licence-clean candidate but no package yet (identity is decided by the
    production agent, then the package goes through the normal review)."""
    from catalog import CATALOG, REJECTED
    from .sources import inventory
    inventory.main()
    cands = json.loads((ROOT / 'registry' / 'inventory.json').read_text())['candidates']
    built = {e['gri'] for e in CATALOG}
    todo: dict[str, list[dict]] = defaultdict(list)
    for c in cands:
        m = (c.get('matches') or [None])[0]
        if (m and m['score'] >= 2 and m['slug'] not in built and (c['id'], m['slug']) not in REJECTED
                and m['status'] != 'archived' and c['license_status'] in ('allowed', 'share-alike')):
            todo[m['slug']].append({'id': c['id'], 'robot': c['robot'], 'maker': c['maker'], 'license': c['license'],
                                    'formats': c['formats'], 'score': m['score']})
    print(f'coverage: {len(todo)} GRI robot(s) with an unused licence-clean description: {", ".join(sorted(todo)) or "none"}')
    if not file_jobs:
        return
    from .worker import enqueue, rest
    n = 0
    for slug, cs in sorted(todo.items()):
        ids = sorted(c['id'] for c in cs)
        seen = rest('GET', f'asset_jobs?select=payload&key=eq.robot:{slug}&task=eq.discover') or []
        if any(sorted(x.get('id') for x in (j.get('payload') or {}).get('candidates', [])) == ids for j in seen):
            continue
        n += enqueue(f'robot:{slug}', 'discover', 4, {'robot': slug, 'candidates': cs,
                     'note': 'check identity and variant, then add a catalog entry (or a REJECTED reason)'})
    print(f'filed {n} coverage job(s)')


def _gh(path: str):
    req = urllib.request.Request(f'https://api.github.com/{path}',
                                 headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'gri-robot-models'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def permissions(file_jobs: bool) -> None:
    """Licence and permission requests posted on makers' GitHub repositories (registry/permissions.json):
    a new answer from someone other than us, or a closed issue, files one 'discover' job
    ('permission:<repo>#<n>') so the production agent reads it and updates the catalog. E-mail requests
    are listed for completeness; their answers arrive in the GRI mailbox."""
    path = ROOT / 'registry' / 'permissions.json'
    if not path.exists():
        return
    reqs = json.loads(path.read_text())
    for q in reqs:
        if q.get('channel') != 'github':
            continue
        try:
            issue = _gh(f"repos/{q['repo']}/issues/{q['number']}")
            comments = _gh(f"repos/{q['repo']}/issues/{q['number']}/comments?per_page=100")
        except Exception as e:  # noqa: BLE001 - rate limit or network: try again tomorrow
            print(f"permission {q['repo']}#{q['number']}: not checked ({type(e).__name__})")
            continue
        replies = [{'user': c['user']['login'], 'at': c['created_at'], 'body': c['body'][:1500], 'url': c['html_url']}
                   for c in comments if c['created_at'] > q['posted'] and c['user']['login'] != q['by']]
        state = issue['state']
        new = len(replies) > q.get('replies_seen', 0) or state != q.get('state', 'open')
        print(f"permission {q['repo']}#{q['number']}: {state}, {len(replies)} answer(s){' NEW' if new else ''}")
        if new and file_jobs:
            from .worker import enqueue
            enqueue(f"permission:{q['repo']}#{q['number']}", 'discover', 2,
                    {'url': q['url'], 'robots': q['robots'], 'state': state, 'answers': replies,
                     'note': 'read the answer; if the licence is settled, update the catalog and rebuild (full review)'})
        q.update(state=state, replies_seen=len(replies), checked_at=datetime.now(timezone.utc).isoformat())
    path.write_text(json.dumps(reqs, indent=1, ensure_ascii=False) + '\n')


def main(argv: list[str]) -> None:
    groups: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    for p in sorted((ROOT / 'robots').glob('*/manifest.json')):
        m = json.loads(p.read_text())
        pr = m.get('provenance') or {}
        if m.get('access') or pr.get('origin') == 'photo-illustration':
            continue
        if pr.get('repository', '').startswith('https://github.com/') and pr.get('commit'):
            groups[(pr['repository'], pr['commit'])].append((m['slug'], folder(pr.get('file', ''))))
    report, jobs = [], []
    for (repo, pinned), pkgs in sorted(groups.items()):
        h = head(repo)
        row = {'repository': repo, 'pinned': pinned, 'head': h, 'packages': [k for k, _ in pkgs], 'checked_at': datetime.now(timezone.utc).isoformat()}
        if h and h != pinned:
            files = changed_files(repo, pinned, h)
            if files is not None:
                files = [x for x in files if relevant(x)]
            hit = sorted({k for k, f in pkgs if files is None or any(x.startswith(f) for x in files)})
            row.update({'changed': True, 'files_changed': None if files is None else len(files), 'affected': hit})
            if hit:
                jobs.append({'key': f"upstream:{repo.removeprefix('https://github.com/')}", 'task': 'discover', 'priority': 3,
                             'payload': {'repository': repo, 'pinned': pinned, 'head': h, 'affected': hit,
                                         'files': (files or [])[:200], 'note': 'update the catalog pin, rebuild, full review'}})
        else:
            row['changed'] = False if h else None
        report.append(row)
        print(f"{repo}: {'unreachable' if not h else 'changed' if row.get('changed') else 'up to date'}"
              f"{' -> ' + ', '.join(row.get('affected', [])) if row.get('affected') else ''}", flush=True)
    (ROOT / 'registry' / 'upstream.json').write_text(json.dumps(report, indent=1) + '\n')
    if jobs and '--no-jobs' not in argv:
        from .worker import enqueue, rest
        # a head that was already checked (job done: rebuilt or found without visual change) is not filed again
        done = {(r['key'], (r.get('payload') or {}).get('head')) for r in
                rest('GET', 'asset_jobs?select=key,payload&task=eq.discover&state=eq.done&key=like.upstream:*') or []}
        n = sum(enqueue(j['key'], j['task'], j['priority'], j['payload']) for j in jobs if (j['key'], j['payload']['head']) not in done)
        print(f'filed {n} discover job(s)')
    if '--no-coverage' not in argv:
        coverage('--no-jobs' not in argv)
    permissions('--no-jobs' not in argv)


if __name__ == '__main__':
    main(sys.argv[1:])
