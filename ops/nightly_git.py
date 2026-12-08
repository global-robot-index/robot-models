"""Git, licence-notice and deploy helpers for ops/nightly.py.

Everything here is conservative on purpose: no force pushes, no history rewrites, every change is made
in a job-owned detached worktree cut from a freshly fetched origin/main, and every write is verified
before it is committed. Anything unexpected raises `Blocked`, which the runner records as a blocker.
"""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import time
from pathlib import Path

HTTP1 = ['-c', 'http.version=HTTP/1.1']
FORBIDDEN = ('--force', '-f', '--force-with-lease', '--force-if-includes', '--mirror', '--delete', '--prune')


class Blocked(Exception):
    """A safe stop: the reason is recorded in the status file and nothing unsafe is attempted."""

    def __init__(self, reason: str, fatal: bool = False):
        super().__init__(reason)
        self.reason, self.fatal = reason, fatal


def sh(cmd: list[str], cwd: Path | str | None = None, timeout: int = 600, env: dict | None = None) -> tuple[int, str]:
    """Run a command in its own process group; on timeout the whole group is killed. -> (rc, stdout+stderr)."""
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = p.communicate()
        return 124, f'timeout after {timeout}s\n{out or ""}'
    return p.returncode, out or ''


def git(cwd: Path | str, *args: str, timeout: int = 180, check: bool = False) -> tuple[int, str]:
    """git with HTTP/1.1; refuses any force/destructive remote option."""
    if any(a in FORBIDDEN or a.startswith('--force') for a in args):
        raise Blocked(f'refusing destructive git option in: git {" ".join(args)}')
    if args and args[0] == 'push' and any(a.startswith('+') for a in args[1:]):
        raise Blocked('refusing forced refspec')
    rc, out = sh(['git', *HTTP1, *args], cwd=cwd, timeout=timeout)
    if check and rc:
        raise Blocked(f'git {" ".join(args[:3])} failed: {out.strip()[-300:]}')
    return rc, out.strip()


def is_ancestor(repo: Path | str, a: str, b: str) -> bool:
    return git(repo, 'merge-base', '--is-ancestor', a, b)[0] == 0


def fetch(repo: Path | str, retries: int = 3) -> None:
    for i in range(retries):
        if git(repo, 'fetch', 'origin', 'main')[0] == 0:
            return
        time.sleep(5 * (i + 1))
    raise Blocked(f'git fetch origin main failed in {repo}')


def prepare_worktree(repo: Path, wt: Path) -> str:
    """Job-owned detached worktree at the latest origin/main. Never touches other sessions' checkouts.
    An existing worktree must be clean (no half-finished work of ours or anyone else's)."""
    fetch(repo)
    if not wt.exists():
        wt.parent.mkdir(parents=True, exist_ok=True)
        git(repo, 'worktree', 'add', '--detach', str(wt), 'origin/main', check=True)
    else:
        if git(wt, 'status', '--porcelain')[1]:
            raise Blocked(f'{wt} has uncommitted changes; leaving it alone')
        if (wt / '.git').is_file() and git(wt, 'rev-parse', '--git-dir')[0] != 0:
            raise Blocked(f'{wt} is not a usable git worktree')
        git(wt, 'checkout', '--detach', 'origin/main', check=True)
    return git(wt, 'rev-parse', 'HEAD', check=True)[1]


def commit_scoped(wt: Path, paths: list[str], message: str) -> str:
    """Stage exactly `paths` and commit. Returns the commit id, or '' when nothing changed."""
    if not paths:
        return ''
    git(wt, 'add', '--', *paths, check=True)
    staged = set(git(wt, 'diff', '--cached', '--name-only')[1].splitlines())
    extra = staged - set(paths)
    if extra:
        git(wt, 'reset', '-q')
        raise Blocked(f'unexpected staged files, nothing committed: {sorted(extra)[:5]}')
    if not staged:
        return ''
    git(wt, 'commit', '-q', '-m', message, check=True)
    return git(wt, 'rev-parse', 'HEAD', check=True)[1]


def safe_push(wt: Path, retries: int = 3, pause: int = 5) -> None:
    """Fast-forward push of HEAD to main over HTTP/1.1. If main moved, rebase our (scoped) commit onto it and
    try again; any conflict aborts and is recorded. Never forces."""
    last = ''
    for i in range(retries):
        rc, last = git(wt, 'push', 'origin', 'HEAD:refs/heads/main', timeout=300)
        if rc == 0:
            return
        time.sleep(pause * (i + 1))
        fetch(wt)
        if not is_ancestor(wt, 'origin/main', 'HEAD'):
            if git(wt, 'rebase', 'origin/main')[0] != 0:
                git(wt, 'rebase', '--abort')
                raise Blocked('origin/main moved and our commit does not rebase cleanly; not pushed')
    raise Blocked(f'push to main failed after {retries} tries: {last[-200:]}')


# --- licence notice ---------------------------------------------------------------------------

def lists(text: str, key: str) -> bool:
    """The key appears as a whole token (gate H only does a substring test, so 'a-b' would match 'a-b-2')."""
    return re.search(rf'(?<![\w.-]){re.escape(key)}(?![\w-])', text) is not None


def notice_edit(old: str, section: tuple[str, str, str], key: str) -> tuple[str, str]:
    """Add `key` to the licence notice. -> (new text, mode) with mode 'present', 'insert' (key appended to the
    'Used for' line of the identical existing section) or 'append' (new section at the end).
    Raises Blocked when an existing section has the same header but another licence text."""
    from gri_models.licenses import BAR, CHANGES, render_section
    source, url, text = section
    if lists(old, key):
        return old, 'present'
    head = f'{BAR}\n{source}  ({url})\nUsed for: '
    body = text or '(licence text not found)'
    tail = f'{CHANGES}\n{BAR}\n{body}\n'
    i = old.find(head)
    while i >= 0:
        j = old.find('\n', i + len(head))
        if j > 0 and old[j + 1:].startswith(tail):
            new = old[:j] + f', {key}' + old[j:]
            break
        i = old.find(head, i + 1)
    else:
        new = old + '\n'.join(render_section(source, url, [key], text)) + '\n'
        return _verify_notice(old, new, key, 'append')
    return _verify_notice(old, new, key, 'insert')


def _verify_notice(old: str, new: str, key: str, mode: str) -> tuple[str, str]:
    if mode == 'append':
        ok = new.startswith(old)
    else:
        j = new.find(f', {key}\n')
        ok = j >= 0 and new[:j] + new[j + len(f', {key}'):] == old
    if not ok or not lists(new, key):
        raise Blocked('notice edit failed verification (earlier bytes would change); not written')
    return new, mode


def notice_group(key: str, root: Path) -> tuple[str, str, str]:
    """(source, url, licence text) of the section the generator would put this package into."""
    import json
    from gri_models.licenses import sections
    slug = json.loads((root / 'robots' / key / 'manifest.json').read_text())['slug']
    for grp, slugs in sections().items():
        if slug in slugs:
            return grp
    raise Blocked(f'{key}: not in the generated licence notice (manifest not auto-checked?)')


# --- deploy -----------------------------------------------------------------------------------

def vercel_deploy(wt: Path, site_checkout: Path, log=print) -> dict:
    """`vercel deploy --prod` from the worktree (link copied from the main site checkout), then wait for READY."""
    if not (wt / '.vercel' / 'project.json').exists():
        if not (site_checkout / '.vercel' / 'project.json').exists():
            raise Blocked('no Vercel project link (.vercel/project.json) in the site checkout')
        shutil.copytree(site_checkout / '.vercel', wt / '.vercel', dirs_exist_ok=True)
    rc, out = sh(['vercel', 'whoami'], cwd=wt, timeout=60)
    if rc:
        raise Blocked(f'vercel not logged in: {out.strip()[-120:]}')
    rc, out = sh(['vercel', 'deploy', '--prod', '--yes'], cwd=wt, timeout=1800)
    urls = re.findall(r'https://[\w.-]+\.vercel\.app', out)
    if rc or not urls:
        raise Blocked(f'vercel deploy failed (rc {rc}): {out.strip()[-300:]}')
    url = urls[-1]
    for _ in range(40):
        rc, info = sh(['vercel', 'inspect', url], cwd=wt, timeout=120)
        if re.search(r'status\s+\W*Ready', info):
            return {'url': url, 'state': 'READY', 'id': (re.search(r'\bid\s+(dpl_\w+)', info) or [None, None])[1]}
        if re.search(r'status\s+\W*(Error|Canceled)', info):
            raise Blocked(f'vercel deployment {url} ended in an error state')
        time.sleep(15)
    raise Blocked(f'vercel deployment {url} not READY after 10 minutes')
