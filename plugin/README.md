# The skeleton plugin

Onboards a repo that already has code onto the ai-sdlc-skeleton. A new
project doesn't need it: template the skeleton and run `/bootstrap`.

## Install and run

In Claude Code, in the repo to onboard:

```
/plugin install skeleton --marketplace syyspe/ai-sdlc-skeleton-personal
/skeleton:onboard
```

Or in two steps: `/plugin marketplace add syyspe/ai-sdlc-skeleton-personal`,
then `/plugin install skeleton@ai-sdlc-skeleton`.

Needs git, python3 and network access to the skeleton's repo. The repo to
onboard needs a clean working tree.

## What it does

1. **Checks.** It refuses a repo with uncommitted changes, one already on
   the skeleton (use `/skeleton-update` there), or the skeleton itself.
2. **Looks for a process the repo already follows**: `CONTRIBUTING.md`, PR
   and issue templates, `CODEOWNERS`, ADR or RFC folders, agent instructions
   (`CLAUDE.md`, `AGENTS.md`, Cursor and Copilot rules), CI rules. If it finds
   one, you decide: it writes `sdlc-adoption.md`, a comparison of the two for
   the team to read; or it stops so you compare them your own way; or it goes
   on.
3. **Installs** the skeleton at the plugin's version, fetched from its tag,
   never over a file the repo already has. `CLAUDE.md`,
   `.claude/settings.json` and `.gitignore` are merged, keeping every line
   of the repo's own. Any other clash is put to you.
4. **Fills** `CLAUDE.md`, the hooks, the autopilot config and `REVIEW.md`
   from the code, and asks only about what it can't find.
5. **Offers** the CI review workflow and `/document-baseline`, and runs
   neither unless asked.
6. **Writes** `.claude/skeleton.json`, so `/skeleton-update` keeps the repo
   current from then on.

It doesn't install bootstrap, the skeleton's `LICENSE`, `SECURITY.md`,
`README.md` or `dependabot.yml`. These, and any file you keep as the repo's
own, go on the marker's `declined` list, and updates leave them alone.

It commits nothing. Review the changes, then commit them on a branch and
open a PR.

## Layout

- `.claude-plugin/plugin.json` — the plugin. Its `version` is the
  skeleton's, and its `repository` is where the onboard fetches it from.
- `skills/onboard/` — the flow (`SKILL.md`), the comparison
  (`adoption.md`) and filling from the code (`fill.md`).
- `scripts/onboard.py` — the parts that must not go wrong silently:
  `check`, `install`, `merge-settings`, `merge-gitignore`, `marker`.
  Tests: `bash plugin/scripts/onboard.test.sh`.
