# meta/ — work on the skeleton itself

This folder records how the skeleton itself changes. It is not part of the
skeleton that repos made from the template get. Bootstrap deletes it from a
new project, because it is on `skeleton_only` in `.claude/skeleton.json`.

| Path | What |
|---|---|
| `brief/<name>.md` | One brief per piece of skeleton work, on branch `meta-<name>` |
| `plans/<name>.plan.md` | Its plan, committed before anything is built |
| `docs/` | How the skeleton's own machinery works, for whoever maintains it |
| `CHANGELOG.md` | One entry per version: what changed, and how a downstream repo takes it |

How the work is done: the `meta` skill (`.claude/skills/meta/SKILL.md`, or
`/meta`). Version scheme and changelog format: `docs/versioning.md`.

A brief stays here after its PR merges. A brief with no `meta-<name>` branch
and no plan is waiting to be started.

Work done before this folder existed has no brief here. Its plans were
deleted before each PR and survive only in git history (e.g. `git log --
plans/autopilot.md`).
