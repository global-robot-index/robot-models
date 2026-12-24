"""Build and review maker-CAD packages in a batch: build, packets, visual, evidence, decide (no publishing).

  python ops/mc_batch.py KEYS.txt            one key per line (blank lines and # comments ignored)
  python ops/mc_batch.py --next 40           the next 40 keys of catalog_auto.json that are not built and not in an earlier batch
  options: --jobs P         keys reviewed in parallel after their build (default 3); builds run one at a time
           --dry            print the plan only
           --all-reviews    run the evidence review even after a failed visual review (default: save the tokens)
           --evidence-model M   default openai/gpt-6.1-terra

Per key, every step is a subprocess under `nice -n 15`:
  1. python -m gri_models.build =KEY --no-render      (a failed size check or build error stops the key: reviews would be wasted)
  2. python -m gri_models.review.run packets =KEY --force
  3. ... visual =KEY
  4. ... evidence =KEY --model openai/gpt-6.1-terra
  5. ... decide =KEY                                  (records the stage and gate letters; NO --publish)
This script never calls `maker_cad approve`, `decide --publish` or anything that publishes (checked in `run_step`).

Result: one line per key in ~/.local/share/gri-models/maker-cad/batch-<date>.tsv (seconds per step, verdicts, stage and
gate letters A-H: letter = pass, - = fail, ? = open); full output per key in <OpenCode temp>/mc-batch-<date>/<key>.log.
Only one batch runs at a time (lock file next to the tsv).
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home() / '.local' / 'share' / 'gri-models' / 'maker-cad'
TMP = Path(os.environ.get('MC_LOGDIR') or '/private/var/folders/dx/ymlzmnz96sv8wj27n5lz3cpr0000gn/T/opencode')
EVIDENCE_MODEL = 'openai/gpt-6.1-terra'
TIMEOUT = {'build': 2400, 'packets': 1800, 'visual': 2400, 'evidence': 2400, 'decide': 900}
FORBIDDEN_WORDS = ('approve', '--publish', 'takedown')
COLS = ['key', 'started', 'build_s', 'build', 'packets_s', 'packets', 'visual_s', 'visual', 'evidence_s', 'evidence', 'decide_s', 'stage', 'gates', 'note']
_write_lock = threading.Lock()


def run_step(cmd: list[str], log: Path, timeout: int) -> tuple[int, float, str]:
    """Run one subprocess at low priority; its output goes to the key's log. Never a publishing command."""
    assert not any(w in ' '.join(cmd) for w in FORBIDDEN_WORDS), f'mc_batch never publishes or approves: {cmd}'
    env = {**os.environ, 'PYTHONPATH': os.environ.get('PYTHONPATH') or f'{ROOT}:{ROOT.parents[1] / "data" / "pipeline"}', 'PYTHONUNBUFFERED': '1'}
    t = time.time()
    with log.open('a') as f:
        f.write(f'\n$ {" ".join(cmd)}   [{time.strftime("%H:%M:%S")}]\n')
        f.flush()
        try:
            p = subprocess.run(['nice', '-n', '15', *cmd], cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
            out, rc = p.stdout + (('\n[stderr]\n' + p.stderr[-4000:]) if p.stderr.strip() else ''), p.returncode
        except subprocess.TimeoutExpired as x:
            out, rc = f'TIMEOUT after {timeout}s\n{(x.stdout or b"")[-2000:] if isinstance(x.stdout, str) else ""}', 124
        f.write(out + f'\n[rc={rc} {time.time() - t:.0f}s]\n')
    return rc, time.time() - t, out


def last_line(out: str, key: str, sep: str = ':') -> str:
    lines = [ln for ln in out.splitlines() if ln.startswith(key + sep) or ln.startswith(key + ' ')]
    return lines[-1] if lines else ''


def parse_build(out: str, key: str) -> tuple[bool, str]:
    ln = last_line(out, key)
    if not ln:
        return False, 'no build line: ' + ' '.join(out.split())[-160:]
    if 'ERROR' in ln:
        return False, ln.split('ERROR', 1)[1].strip()[:200]
    m = re.search(r'checks=(\S+) \[(.*?)\]', ln)
    if not m:
        return False, ln[:200]
    return m.group(1) == 'auto-checked', 'ok' if m.group(1) == 'auto-checked' else f'failed checks: {m.group(2)}'


def parse_review(out: str, key: str) -> str:
    """'pass', or the verdict followed by the criteria that did not pass: 'fail parts_labels=fail exploded_view=uncertain'."""
    ln = last_line(out, key)
    if not ln:
        return 'none: ' + ' '.join(out.split())[-80:]
    m = re.match(re.escape(key) + r':\s*(\S+)(.*)', ln)
    if not m:
        return ln[:80]
    crit = re.split(r'tools=\d+', m.group(2), 1)[-1].strip() if 'tools=' in m.group(2) else ''
    return (m.group(1) + (' ' + crit if crit else ''))[:160]


def py(*a: str) -> list[str]:
    return [sys.executable, '-m', *a]


def review_chain(key: str, log: Path, row: dict, all_reviews: bool, model: str) -> None:
    flt = f'={key}'
    rc, s, out = run_step(py('gri_models.review.run', 'packets', flt, '--force'), log, TIMEOUT['packets'])
    ln = last_line(out, key, ' ')
    row['packets_s'], row['packets'] = round(s), ('ok' if ' ok ' in f' {ln} ' and 'FAILED' not in ln else (ln[:120] or f'rc={rc}'))
    if row['packets'] != 'ok':
        row['note'] = 'stopped: packet failed'
    else:
        rc, s, out = run_step(py('gri_models.review.run', 'visual', flt), log, TIMEOUT['visual'])
        row['visual_s'], row['visual'] = round(s), parse_review(out, key)
        if row['visual'].split(' ')[0] == 'fail' and not all_reviews:
            row['note'] = 'evidence skipped: visual review failed'
        else:
            rc, s, out = run_step(py('gri_models.review.run', 'evidence', flt, '--model', model), log, TIMEOUT['evidence'])
            row['evidence_s'], row['evidence'] = round(s), parse_review(out, key)
    rc, s, out = run_step(py('gri_models.review.run', 'decide', flt), log, TIMEOUT['decide'])
    row['decide_s'] = round(s)
    m = re.match(re.escape(key) + r':\s*(\S+)\s*([A-H?-]*)', last_line(out, key))
    row['stage'], row['gates'] = (m.group(1), m.group(2)) if m else ('?', '')


def finish(path: Path, row: dict) -> None:
    with _write_lock:
        new = not path.exists()
        with path.open('a') as f:
            if new:
                f.write('\t'.join(COLS) + '\n')
            f.write('\t'.join(str(row.get(c, '')).replace('\t', ' ').replace('\n', ' ') for c in COLS) + '\n')
    print('\t'.join(str(row.get(c, '')) for c in COLS), flush=True)


def earlier_keys() -> set[str]:
    out = set()
    for p in HOME.glob('batch-*.tsv'):
        out |= {ln.split('\t')[0] for ln in p.read_text().splitlines()[1:] if ln.strip()}
    return out


def next_keys(n: int, auto=HOME / 'catalog_auto.json') -> list[str]:
    sys.path.insert(0, str(ROOT))
    from gri_models import maker_cad
    done = earlier_keys() | set(maker_cad.approvals()) | maker_cad.takedowns()
    keys = []
    for e in json.loads(auto.read_text()):
        k = e.get('asset') or e['gri']
        if k in done or (ROOT / 'robots' / k / 'manifest.json').exists():
            continue
        keys.append(k)
        if len(keys) >= n:
            break
    return keys


def main(argv: list[str]) -> int:
    opt = lambda n, d=None: argv[argv.index(n) + 1] if n in argv else d  # noqa: E731
    jobs, model = int(opt('--jobs', 3)), opt('--evidence-model', EVIDENCE_MODEL)
    if '--next' in argv:
        keys = next_keys(int(opt('--next')))
    else:
        f = next((a for i, a in enumerate(argv) if not a.startswith('--') and (i == 0 or argv[i - 1] not in ('--jobs', '--next', '--evidence-model'))), None)
        if not f:
            print(__doc__)
            return 1
        keys = [ln.strip() for ln in Path(f).read_text().splitlines() if ln.strip() and not ln.startswith('#')]
    day = time.strftime('%Y%m%d')
    tsv, logdir = HOME / f'batch-{day}.tsv', TMP / f'mc-batch-{day}'
    print(f'{len(keys)} keys, {jobs} reviews in parallel -> {tsv}; logs in {logdir}', flush=True)
    if '--dry' in argv:
        print('\n'.join(keys))
        return 0
    HOME.mkdir(parents=True, exist_ok=True)
    logdir.mkdir(parents=True, exist_ok=True)
    lock = (HOME / 'batch.lock').open('w')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print('another mc_batch is running (batch.lock)')
        return 2
    pool = ThreadPoolExecutor(jobs)
    futures = []

    def after(key, log, row):
        try:
            review_chain(key, log, row, '--all-reviews' in argv, model)
        except Exception as x:  # noqa: BLE001
            row['note'] = f'review error {type(x).__name__}: {x}'
        finish(tsv, row)

    for key in keys:
        log = logdir / f'{key}.log'
        row = {'key': key, 'started': time.strftime('%Y-%m-%dT%H:%M:%S')}
        rc, s, out = run_step(py('gri_models.build', f'={key}', '--no-render'), log, TIMEOUT['build'])
        ok, why = parse_build(out, key)
        row['build_s'], row['build'] = round(s), why
        if not ok:
            row['note'] = 'stopped: build'
            finish(tsv, row)
            continue
        futures.append(pool.submit(after, key, log, row))
    for f in futures:
        f.result()
    pool.shutdown()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
