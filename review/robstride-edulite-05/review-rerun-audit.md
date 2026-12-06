# EL05 visual re-review audit — 7 December 2026

Version `1508caa23c80`, evidence basis `0c34449e1795`.

## Why the parent's first command returned no output

The candidate was present on local branch `models-coverage-batch`, selected by
`=robstride-edulite-05`; the packet was fresh. The default command silently reused
the existing same-version uncertain `visual-2.json`.

`gri_models/review/run.py:135–143` skips a matching previous review unless a
retry condition applies. `_refs_newer` (lines 98–101) compares only `refs.json`
mtime with the latest visual record, not render or sheet mtimes. The additional
underside renders and sheet were newer, but unchanged `refs.json` was older:

- refs.json: `1796574744.2611673`
- visual-2.json: `1796574991.1914837`
- output-bottom: `1796575231.4505157`
- output-oblique: `1796575239.5930977`
- sheet.png: `1796575239.662111`

This was cache-selection behaviour, not a missing catalog entry or an attempt
limit. The same-model `--retry-uncertain` path would not apply. No timestamps,
review counts, previous records, criteria or gates were changed.

## Actual supported command executed

Working directory: `/Users/julieng/Projects/GRI/worktrees/models-coverage-batch`

```sh
PYTHONPATH=.:/Users/julieng/Projects/GRI/data/pipeline \
GRI_WEBSITE=/Users/julieng/Projects/GRI/worktrees/models-robinw-notice-reconcile \
/Users/julieng/Projects/GRI/data/robot-models/.venv/bin/python -u \
  -m gri_models.review.run visual '=robstride-edulite-05' --redo --max 1
```

The CLI's supported `--redo` flag clears only the in-memory prior-review
selection. `reviewers.py:311–314` appends the next numbered record.
The substantive new underside evidence justified this fresh independent review.

Result: **pass**, 17 seconds, `openai/gpt-6.1-terra`, six read tool calls,
`reviews/visual-3.json`. It opened front, perspective, parts,
`renders/closeup-output-oblique.png`, and both maker references. All criteria,
including completeness, passed; defects empty; errors empty; no invalid flag.

The preceding `visual-1.json`, `visual-2.json` and `evidence-1.json` were
hash-checked unchanged. The evidence pass still applies to the same basis.
No model publication or outreach occurred.

## Publication prerequisite

Read-only `gates.evaluate` on this exact version initially passed A–G; H alone
failed because the site public licence notice did not yet list EL05. Full
MIT + Apache-2.0 + GRI NOTICE is being added through the normal site notice
workflow. Deployment/live verification and final read-only gate results are
recorded separately; this audit is not a publication action.
