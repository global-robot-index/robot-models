# v2 outreach drafts (2026-12-08): scannable format with UTM

Nothing here has been sent. These re-render the eight requests sent on 2026-12-08 (Leju, Leadshine, Neuromeka, DOBOT, ZsiBot, Ghost Robotics, HEBI, Petoi) with `ops/outreach_email.py`; the facts are copied from the sent drafts. Yaskawa and Orbbec were dropped and are not re-rendered.

- `<slug>.json` is the spec; `<slug>.html` (email) or `<slug>.issue-body.md` + `<slug>.issue.md` (GitHub issue) is the output.
- Regenerate: `python3 ops/outreach_email.py docs/requests/2026-12-08/v2/*.json --out-dir docs/requests/2026-12-08/v2` (prints the send command of each).
- UTM on every globalrobotindex.com link: `utm_source=outreach`, `utm_medium=email` (issues: `github-issue`), `utm_campaign=3d-permission-2026-12`, `utm_content=<slug>`. `site/src/lib/channels.ts` classifies the email links as channel `email` (source `outreach`) and the issue links as `referral`.
- `ghost-robotics-vision-60.followup.*`: follow-up to the automatic support-ticket reply; `.followup.dry.txt` is the `ghl_mail.py --dry` output.
