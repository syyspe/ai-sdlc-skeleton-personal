# Rename the software factory to autopilot

"Factory" suggests a fixed process turning out near-identical products, and
that repetition is what makes the output trustworthy without anyone
watching. Ours has the fixed process, the sdlc stages, but every product is
different: it builds whatever change the brief asks for. Autopilot fits
better. It flies whatever route it's given, follows a fixed procedure, and
hands control back when conditions leave its limits. That matches a run: the
brief is the route, the stages are the procedure, and a stopped run hands
control back.

Work on the skeleton itself, so there's no brief and no slug: one branch,
`autopilot`, and one PR. This file is the plan. The PR's last commit deletes
it, so repos made from the template don't inherit it.

## Names

| Was | Becomes |
|---|---|
| `.claude/factory/` | `.claude/autopilot/` |
| `.claude/skills/factory/`, `/factory` | `.claude/skills/autopilot/`, `/autopilot` |
| agents `factory-plan`, `-plan-check`, `-build`, `-review`, `-docs` | `autopilot-plan`, `-plan-check`, `-build`, `-review`, `-docs` |
| run logs `.factory/` (`runs/`, `proof/`) | `.autopilot/` |
| env var `FACTORY_RUN` | `AUTOPILOT_RUN` |
| Python constant `FACTORY` (run.py, proof.py), shell `$FACTORY` (session.test.sh) | `AUTOPILOT` |
| prose: "the software factory", "the factory", "a factory run" | "the autopilot", "an autopilot run" |

Not renamed:

- `field(default_factory=...)` in `proof.py` and `session.py`. That's the
  dataclasses keyword, not our name.
- Recorded history: commit messages and past PR titles.
- Anything outside this repo: the downstream repos (job-app, gwt) and the
  `syyspe/factory-trial` and `factory-trial-web` repos. Downstream repos pick
  up the rename at their next skeleton sync.

## Decisions

- **Move, don't copy.** `git mv` the directories and agent files, so history
  follows them. No compatibility shims: no symlink from the old path, no
  fallback that reads `.factory/` or `FACTORY_RUN`. Nothing outside this repo
  calls them, and a downstream repo changes them all at once in its sync.
- **Keep `.factory/` in `.gitignore`**, beside the new `.autopilot/`, with a
  comment saying it holds logs from before the rename. A downstream repo that
  syncs still has its old `.factory/` logs on disk. Without that line they
  would stop being ignored, and they hold file contents and command output.
- **Say what the autopilot is for.** The autopilot README's opening gets a
  short paragraph: it builds any kind of change, not one repeated kind, and
  the bounds come from the brief. The `/autopilot` readiness check (nothing
  left to ask), the plan check and the build's checkpoints are what make an
  unattended run reliable. A well-bounded brief matters more than a familiar
  kind of task. One line notes that it was called the software factory
  before, for anyone who finds the old name in history or a downstream repo.
- **Prose reads naturally, not by search and replace.** Each sentence gets
  re-read after the change: articles ("a factory run" → "an autopilot run"),
  capitalisation at the start of a sentence, and lines that wrap differently.

## Work order

1. **Move the files.** `git mv` `.claude/factory/` → `.claude/autopilot/`,
   `.claude/skills/factory/` → `.claude/skills/autopilot/`, and the five
   `factory-*.md` agents. Update each agent's and the skill's `name:` and
   `description:` frontmatter, and the paths run.py uses to start agents and
   ask for skills. Tests: the autopilot tests below, run from the new path.
2. **Identifiers.** `FACTORY_RUN` → `AUTOPILOT_RUN` (session.py,
   session-start-check.sh and its test, plan-stage.test.sh), the `FACTORY`
   constant and `$FACTORY` shell variable, and the `.factory/` log paths in
   the code, tests and `.gitignore` (keeping the old line, as decided above).
   Tests: as above, plus `session-start-check.test.sh`.
3. **Prose.** Every remaining mention, in README.md, CLAUDE.md, the autopilot
   README and tests' recordings README, the skills (`sdlc` and its stage
   files, `bootstrap`, `skills/README.md`, the autopilot skill),
   `verifier.md`, `plans/TEMPLATE.plan.md`, and comments and messages in the
   code. Add the "what the autopilot is for" paragraph.
4. **Delete this plan.**

## Done when

- `grep -rni factory --exclude-dir=.git .` finds only `default_factory`, the
  `.factory/` line in `.gitignore` and its comment, and the autopilot
  README's note on the old name.
- These pass: every `.claude/autopilot/tests/*.test.sh`,
  `.claude/hooks/session-start-check.test.sh`,
  `.claude/hooks/default-branch-guard.test.sh`, and
  `python3 .claude/autopilot/run.py` with no slug prints its usage.
- A fresh session lists the `autopilot-*` agents and the `/autopilot` skill,
  and no `factory` ones.
