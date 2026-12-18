---
brief: meta/brief/autopilot-output.md
branch: meta-autopilot-output
date: 2026-12-18
---

# The autopilot says where it is, and what to do when it's done — Plan

## What was tried (brief, open questions)

On 2026-12-18, in scratch repos and by looking at django-m after its run:

- **`git switch <slug>` in the main checkout fails**, as the brief says:
  `'s' is already checked out at ...`.
- **`git worktree remove` works with ignored files there** (`node_modules`,
  `.env`), and deletes them. It refuses when there are untracked or changed
  files, so a fix the user forgot to commit isn't lost.
- **`git branch -d` works after a merge commit and after a squash merge**,
  also when GitHub has deleted the branch. It refuses in one case: a squash
  merge, the branch deleted on GitHub, and git set to prune on fetch. Git
  then names `git branch -D` itself.
- **Docker leaves things behind.** Compose names a project after its folder,
  so django-m's tests made one for the worktree. Hours after the merge it
  still has a running database container, two volumes, a network and a 224 MB
  image. Removing the worktree doesn't touch them, and takes away the
  compose file that makes removing them easy.
- **`red` and `green` are used in the logs**: the gate lines,
  `gates.jsonl`, `turns.jsonl` and the PR's gate table. They stay there.
- **The description rule works on real plans.** Tried on 11 plans from
  django-m and the trial repos. 026 gives "Add and remove", "How long it
  lasts", "The compare page", "The count in the header", and so on. A step
  written as one long sentence is cut: "`clearsessions` in
  `docker/start.sh`, after `migrate` (it needs the…".

## Affected files

- `.claude/autopilot/finish.py` — new: the text a finished run ends with.
- `.claude/autopilot/run.py` — ends with it, on the terminal and in `run.md`.
- `.claude/autopilot/repo.py` — the default branch's name, which `ship.py`
  works out today and `finish.py` needs too.
- `.claude/autopilot/ship.py` — uses that.
- `.claude/autopilot/config.py` — the optional key `cleanup`.
- `.claude/autopilot/documents.py` — a step's description.
- `.claude/autopilot/progress.py` — a task knows how many steps there are,
  and its label for the terminal.
- `.claude/autopilot/agents.py`, `build_stage.py` — print the label.
- `.claude/autopilot/tests/ship-stage.test.sh`, `build-stage.test.sh`,
  `verify-stage.test.sh`, `preflight.test.sh` — see Work order.
- `plans/TEMPLATE.plan.md` — a step starts with a short phrase.
- `.claude/autopilot/README.md`, `README.md`,
  `.claude/skills/autopilot/SKILL.md` — docs.
- At Ship: `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md`.

## Work order

1. **Say what the build is on.** `documents.py` gets the description: the
   step's text without its number and bold, up to the first colon or full
   stop before a space, dash between spaces, or line of bullets; past 70
   characters it is cut at a word, with `…`. The line that starts a build
   turn becomes `build: <description> (step 6/8, test)`, with `code` for the
   turn after it and nothing for a step without a test. Rework reads
   `build: fixing what was found (rework)`. A turn that fixes a failed gate
   prints its step's line again, as now. The step's name in the logs, the
   gate lines and the prompts stays. — test: `build-stage.test.sh`: the lines
   of a whole build; a run that continues at step 2 of 2; a long step is
   cut; a description with bold, and one ending at a dash.
   `verify-stage.test.sh`: the rework line.
2. **End with the next steps.** `finish.py` writes the brief's text from the
   job: the PR's address, the proof page, the worktree, the main checkout and
   the default branch. Paths are quoted for the shell. `run.py` prints it, and
   puts it in `run.md`. — test: `ship-stage.test.sh`: the whole text on the
   terminal and in `run.md`; without the proof line when the plan has
   nothing to prove; with "its dependencies installed" only when there is a
   `setup`; the printed cleanup commands, run after the fixture's PR is
   merged, leave no worktree and no branch.
3. **A project's own cleanup.** An optional `"cleanup"` in `config.json`, a
   command as `setup` is. The ending prints it in step 4, run in the worktree
   before that is removed. The runner never runs it. — test:
   `ship-stage.test.sh`: the line is there with the key, before `git worktree
   remove`, and absent without it. `preflight.test.sh`: one that isn't a
   string stops at load.
4. **The plan template.** Its Work order asks for a short phrase first:
   `<short phrase>: <what this step does>`. — test: none: instructions only.
5. **Docs.** The autopilot README: the ending, the build line, and
   `cleanup` in the Configuration table. The root README's "Read the PR" step
   says the run prints what is left to do. The `/autopilot` skill: what
   the run ends with, and to suggest `cleanup` where it fills in `setup`, when
   the project's commands use Docker Compose. — test: none: docs only.

## Assumptions

- **`cleanup` is a new config key that the brief doesn't have.** The brief
  left open whether to say anything about Docker. Rejected:
  - *Printing `docker compose down --volumes` when there is a compose file.*
    If the project fixes its compose name, in the file or in a copied
    `.env`, the worktree's stack is the user's own, and the command would
    delete their development database. Only the project can know that.
  - *A general "clean up any containers".* It doesn't say how.
- For django-m it would be `docker compose down --volumes --rmi local`: its
  compose name comes from the folder, so that reaches the worktree's stack
  only. Setting it there is work in that repo, not here.
- **`-d`, not `-D`**, to delete the branch: it protects commits the user made
  in the worktree and didn't push. In the one case where it refuses, git says
  what to do.
- **Building and running it stays a pointer to `CLAUDE.md`.** A stack that
  publishes a fixed port, as django-m's does with 80, can't run beside the
  user's own. The ending doesn't go into that.

## Tests

- Updated: `build-stage.test.sh`, `verify-stage.test.sh`,
  `ship-stage.test.sh`, `preflight.test.sh`, all in
  `.claude/autopilot/tests/`. The checks for `The PR is open: <address>`
  change with the text.
- Failure cases: `cleanup` not a string → stops at load, and names the key.
- Verification command: all `*.test.sh`, run in parallel: `git ls-files
  '*.test.sh' | xargs -P 5 -I{} sh -c 'bash {} >/dev/null 2>&1 || echo
  "FAILED: {}"'`

## Docs

- Update: `.claude/autopilot/README.md`, `README.md`,
  `.claude/skills/autopilot/SKILL.md` (step 5).

## Proof

A live run in the CLI trial repo with a small new brief, on Sonnet, capped at
3 USD; the earlier ones there cost about 1. It opens a real draft PR. With
`"sandbox": false` it also covers step 4c of the 3.1.0 proof: the PR says
the run was not sandboxed.

1. The end of that run — the next steps, with that repo's real paths.
2. `bash .claude/autopilot/tests/ship-stage.test.sh` — 0 failed, the cases
   without a proof page and without `setup` among them.
3. `cat .autopilot/runs/<slug>/*/run.md` — the same steps.
4. `grep ' build: ' .autopilot/runs/<slug>/*/run.md` — each line has a
   description and `step n/m`.
5. The description rule, run over django-m's plans, read only — short
   phrases, none over 71 characters.
6. `grep -n -A3 '## Work order' plans/TEMPLATE.plan.md` — asks for the phrase.
7. `grep -n 'cleanup' .claude/autopilot/README.md
   .claude/skills/autopilot/SKILL.md` — documented.

The user merges or closes the PR. After a merge, the printed cleanup commands
are run as they stand.

## Version

**3.2.0**, minor: new output and an optional key, which copy across cleanly.
Changelog: Copy for `.claude/autopilot/` (but its `config.json`) and
`.claude/skills/autopilot/SKILL.md`, and for `plans/TEMPLATE.plan.md` where
the project hasn't changed it. Merge by hand, optional: `README.md`. Then:
a project whose commands start containers may want to set `"cleanup"`.
Nothing for the `skeleton_only` list.
