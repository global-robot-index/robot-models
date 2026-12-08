"""Offline tests for the unattended nightly runner (ops/nightly.py): lock, pause file, refusal to publish on
non-pass gates, licence notice edits, safe git pushes. Run: .venv/bin/python -m pytest -q tests/test_nightly.py"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ops'))
import nightly  # noqa: E402
import nightly_git as ng  # noqa: E402

ALL = 'ABCDEFGH'


def gates(**over):
    return {g: {'pass': over.get(g, True), 'note': over.get(g + '_note', '')} for g in ALL}


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(nightly, 'HOME_DIR', tmp_path / 'state')
    return tmp_path / 'state'


# --- lock and pause -------------------------------------------------------------------------

def test_lock_is_exclusive_and_released(home):
    first = nightly.acquire_lock()
    assert first
    assert nightly.acquire_lock() is None  # second run must not overlap
    first.close()
    again = nightly.acquire_lock()
    assert again
    again.close()


def test_main_exits_when_locked(home, monkeypatch):
    called = []
    monkeypatch.setattr(nightly, 'Run', lambda *a, **k: called.append(1))
    held = nightly.acquire_lock()
    assert nightly.main([]) == 0
    assert not called
    held.close()


def test_pause_file_exits_immediately(home, monkeypatch):
    called = []
    monkeypatch.setattr(nightly, 'Run', lambda *a, **k: called.append(1))
    home.mkdir(parents=True)
    (home / 'PAUSE').write_text('')
    assert nightly.main([]) == 0
    assert not called
    assert 'paused' in (home / 'status.json').read_text()
    assert nightly.acquire_lock()  # it did not even take the lock


def test_pause_during_run_stops_before_next_stage(home):
    r = nightly.Run(dry=True)
    ran = []
    r.st_preflight = lambda: ran.append('preflight') or (home / 'PAUSE').write_text('')
    r.st_discover = lambda: ran.append('discover')
    r.execute()
    assert ran == ['preflight']
    assert any('PAUSE' in b for b in r.s['blockers'])


# --- gates: nothing publishes unless every gate passes -----------------------------------------

def evaluator(table):
    return lambda key, v: table[key]


@pytest.mark.parametrize('bad', [False, None])
@pytest.mark.parametrize('gate', list(ALL))
def test_publishable_refuses_any_non_pass_gate(gate, bad):
    ev = evaluator({'k': (gates(**{gate: bad}), 'ready_to_publish', 'x')})
    ok, refused = nightly.publishable(['k'], ev, lambda k: 'v')
    assert ok == [] and 'k' in refused


def test_publishable_refuses_wrong_stage_even_if_gates_true():
    ev = evaluator({'k': (gates(), 'evidence_insufficient', 'x')})
    assert nightly.publishable(['k'], ev, lambda k: 'v')[0] == []


def test_publishable_accepts_all_pass_and_survives_errors():
    def ev(key, v):
        if key == 'boom':
            raise RuntimeError('db down')
        return gates(), 'ready_to_publish', 'all gates passed'
    ok, refused = nightly.publishable(['good', 'boom'], ev, lambda k: 'v')
    assert ok == ['good'] and 'boom' in refused


def run_with(table, live_has, monkeypatch, home):
    calls = []
    r = nightly.Run(dry=False)
    r.cands = list(table)
    r.gates = SimpleNamespace(evaluate=evaluator(table))
    r.state = SimpleNamespace(version=lambda k: 'v1', get=lambda k: {'stage': 'published', 'version': 'v1'})
    r.rr = SimpleNamespace(healthy=lambda s: None, SITE='https://example.invalid')
    r.live_notice = lambda: ' '.join(live_has)
    r.py = lambda *a, **k: calls.append(a) or (0, ''.join(f'{x}: smoke ok\n' for x in live_has))
    monkeypatch.setattr(nightly, 'ROOT', home)  # no manifests: only ready/other categories are used here
    return r, calls


def test_publish_stage_never_publishes_failed_candidates(home, monkeypatch):
    table = {'bad-a': (gates(F=None), 'evidence_insufficient', 'x'),
             'bad-b': (gates(C=False), 'corrections_required', 'x'),
             'bad-c': (gates(), 'awaiting_review', 'x')}
    r, calls = run_with(table, [], monkeypatch, home)
    r.st_publish()
    assert not any('--publish' in a for a in calls)
    assert r.s['published'] == []


def test_publish_stage_sends_only_gate_passing_keys_with_live_notice(home, monkeypatch):
    table = {'good': (gates(), 'ready_to_publish', 'ok'),
             'nonotice': (gates(), 'ready_to_publish', 'ok'),
             'bad': (gates(G=False), 'corrections_required', 'x')}
    r, calls = run_with(table, ['good'], monkeypatch, home)
    r.st_publish()
    pub = [a for a in calls if '--publish' in a]
    assert len(pub) == 1 and pub[0][1] == '=good'
    assert r.s['published'] == ['good']


def test_classify_notice_only_failure():
    G = gates(H=False, H_note='missing provenance field or licence notice (notice listed: False)')
    man = {'source': 's', 'source_url': 'u', 'license': 'l', 'provenance': {'commit': 'c'}, 'fidelity': {'label': 'f'}}
    out = nightly.classify(['a'], lambda k, v: (G, 'corrections_required', 'H'), lambda k: 'v', lambda k: man)
    assert out['a']['cat'] == 'notice'
    man2 = dict(man, provenance={})  # a missing provenance field is not a notice problem
    out = nightly.classify(['a'], lambda k, v: (G, 'corrections_required', 'H'), lambda k: 'v', lambda k: man2)
    assert out['a']['cat'] == 'other'
    G2 = gates(H=False, F=None, H_note='notice listed: False')
    out = nightly.classify(['a'], lambda k, v: (G2, 'corrections_required', 'H'), lambda k: 'v', lambda k: man)
    assert out['a']['cat'] == 'other'


# --- licence notice edits -----------------------------------------------------------------------

def test_notice_edit_append_insert_present():
    from gri_models.licenses import render_section
    sec = ('acme/arm', 'https://github.com/acme/arm', 'MIT licence text')
    old = 'header\n\n' + '\n'.join(render_section(*sec[:2], ['acme-one'], sec[2])) + '\n'
    new, mode = ng.notice_edit(old, sec, 'acme-two')
    assert mode == 'insert' and new.replace(', acme-two', '', 1) == old and ng.lists(new, 'acme-two')
    assert ng.notice_edit(new, sec, 'acme-two') == (new, 'present')
    other = ('other/repo', 'https://github.com/other/repo', 'Apache text')
    new2, mode = ng.notice_edit(old, other, 'other-one')
    assert mode == 'append' and new2.startswith(old) and ng.lists(new2, 'other-one')


def test_notice_edit_same_header_other_text_gets_own_section():
    from gri_models.licenses import render_section
    old = '\n'.join(render_section('acme/arm', 'u', ['acme-one'], 'MIT')) + '\n'
    new, mode = ng.notice_edit(old, ('acme/arm', 'u', 'MIT, modified'), 'acme-two')
    assert mode == 'append' and new.startswith(old)


def test_lists_is_token_exact():
    assert ng.lists('Used for: foo-bar-2', 'foo-bar') is False  # gate H's substring test would accept this
    assert ng.lists('Used for: foo-bar, x', 'foo-bar')


# --- git safety ---------------------------------------------------------------------------------

def g(cwd, *a):
    return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repos(tmp_path):
    bare = tmp_path / 'origin.git'
    subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(bare)], check=True)
    seed = tmp_path / 'seed'
    subprocess.run(['git', 'clone', '-q', str(bare), str(seed)], check=True, capture_output=True)
    g(seed, 'config', 'user.email', 't@t')
    g(seed, 'config', 'user.name', 't')
    (seed / 'a.txt').write_text('1\n')
    g(seed, 'add', '.')
    g(seed, 'commit', '-q', '-m', 'init')
    g(seed, 'push', '-q', 'origin', 'HEAD:main')
    return SimpleNamespace(bare=bare, seed=seed, tmp=tmp_path)


def test_force_options_are_refused(repos):
    for args in (('push', '--force', 'origin', 'HEAD:main'), ('push', '-f', 'origin', 'HEAD:main'),
                 ('push', 'origin', '+HEAD:main'), ('push', '--force-with-lease')):
        with pytest.raises(ng.Blocked):
            ng.git(repos.seed, *args)


def test_worktree_commit_push_and_race_rebase(repos):
    wt = repos.tmp / 'wt'
    ng.prepare_worktree(repos.seed, wt)
    g(wt, 'config', 'user.email', 't@t')
    g(wt, 'config', 'user.name', 't')
    (wt / 'n.txt').write_text('notice\n')
    assert ng.commit_scoped(wt, ['n.txt'], 'add notice')
    # someone else pushes to main meanwhile
    (repos.seed / 'other.txt').write_text('x\n')
    g(repos.seed, 'add', '.')
    g(repos.seed, 'commit', '-q', '-m', 'other')
    g(repos.seed, 'push', '-q', 'origin', 'HEAD:main')
    ng.safe_push(wt, pause=0)
    log = g(repos.bare, 'log', '--format=%s', 'main')
    assert log.splitlines() == ['add notice', 'other', 'init']  # their commit kept, ours on top, no force


def test_push_conflict_blocks_and_never_overwrites(repos):
    wt = repos.tmp / 'wt'
    ng.prepare_worktree(repos.seed, wt)
    g(wt, 'config', 'user.email', 't@t')
    g(wt, 'config', 'user.name', 't')
    (wt / 'a.txt').write_text('ours\n')
    ng.commit_scoped(wt, ['a.txt'], 'ours')
    (repos.seed / 'a.txt').write_text('theirs\n')
    g(repos.seed, 'commit', '-q', '-am', 'theirs')
    g(repos.seed, 'push', '-q', 'origin', 'HEAD:main')
    with pytest.raises(ng.Blocked):
        ng.safe_push(wt, pause=0)
    assert g(repos.bare, 'show', 'main:a.txt') == 'theirs'
    assert not g(wt, 'status', '--porcelain')  # rebase aborted, worktree clean


def test_dirty_worktree_is_left_alone(repos):
    wt = repos.tmp / 'wt'
    ng.prepare_worktree(repos.seed, wt)
    (wt / 'a.txt').write_text('someone elses work\n')
    with pytest.raises(ng.Blocked):
        ng.prepare_worktree(repos.seed, wt)
    assert (wt / 'a.txt').read_text() == 'someone elses work\n'


def test_commit_scoped_refuses_extra_staged_files(repos):
    wt = repos.tmp / 'wt'
    ng.prepare_worktree(repos.seed, wt)
    g(wt, 'config', 'user.email', 't@t')
    g(wt, 'config', 'user.name', 't')
    (wt / 'x.txt').write_text('x')
    g(wt, 'add', 'x.txt')
    (wt / 'y.txt').write_text('y')
    with pytest.raises(ng.Blocked):
        ng.commit_scoped(wt, ['y.txt'], 'm')


# --- release records ----------------------------------------------------------------------------

def test_queue_live_moves_counts_once():
    import json
    d = {'generated': 'old', 'counts': {'live': 5, 'source_audit_pending': 3},
         'listings': [{'slug': 'a', 'status': 'source_audit_pending', 'source': None, 'blocker': 'x'}]}
    text = json.dumps(d, indent=2, ensure_ascii=False) + '\n'
    new, note = nightly.queue_live(text, 'a', {'repository': 'https://github.com/o/r', 'commit': 'c', 'file': 'f.urdf'}, 'T')
    out = json.loads(new)
    assert out['counts'] == {'live': 6, 'source_audit_pending': 2}
    assert out['listings'][0]['status'] == 'live' and out['listings'][0]['source'] == 'git:https://github.com/o/r@c:f.urdf'
    assert nightly.queue_live(new, 'a', {}, 'T')[0] == new  # idempotent
