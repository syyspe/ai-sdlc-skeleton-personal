---
brief: meta/brief/autopilot-brief.md
branch: meta-autopilot-brief
date: 2026-12-22
---

# A brief written for the autopilot, and the run started from it — Plan

## What was tried (brief, open questions)

On 2026-12-22, with Claude Code 2.1.355 on WSL2:

- **`claude -p` works from inside a session.** With the flags `session.py`
  uses, a session started from another session's shell started, resumed with
  its context, and left its transcript where `usage.py` looks for it.
- **Stopping a background task sends SIGTERM, and SIGKILL about 1.4 seconds
  later.** A child in a session of its own was gone too afterwards.
- **`run.py` doesn't handle SIGTERM.** It dies at once: no `run.md`, no cost,
  and with a plain `kill` its agent goes on without it. SIGINT ends it well.
  But a program started with `&` from a script ignores SIGINT, so SIGINT isn't
  what the session should rely on.
- **Interrupting an agent can take longer than 1.4 seconds.** Ctrl-C gives it
  up to 30 to send its result. A stop by SIGTERM has to kill it instead.
- **A background task isn't held to a foreground command's 10 minutes**: one of
  11 minutes ran to its end. A longer one wasn't tried. A watcher (the
  Monitor tool) ends after 30 minutes at most, and is then started again.
- **After step 1, the same stop ends a run cleanly**: `run.py` with a fake
  agent that ignores interrupts, stopped as a background task, wrote `run.md`
  and left no agent.
- **The lines can be matched.** A stage's turn is `<stage>: <what it does>`,
  with a stage from `config.py`'s `STAGES`; a gate is `...: ok: <gate>` or
  `...: FAILED: <gate>`. Each run ends with a `Used:` line. `run.py` needs no
  new output. django-m's run of 25 minutes printed well over 100 lines.
- **Permission: not tried.** The start is an ordinary Bash call, which the
  user is there to allow. The live proof shows whether auto mode lets it
  through after a yes.

## Affected files

- `.claude/autopilot/run.py` — turns SIGTERM into a stop by the user.
- `.claude/autopilot/shell.py` — the exception for it, beside `Stopped`.
- `.claude/autopilot/call.py` — on that exception, kills the agent at once.
- `.claude/autopilot/updates.py` — new: the lines of a run's output worth
  telling the user.
- `.claude/autopilot/tests/preflight.test.sh`, `plan-stage.test.sh` — the
  stop; `tests/updates.test.sh` — new.
- `.claude/skills/autopilot/SKILL.md` — the new way in, the start and the
  reactions.
- `.claude/agents/autopilot-plan.md` — what `Left to the planner:` means.
- `.claude/skills/sdlc/SKILL.md` — "Unattended" names the way in.
- `.claude/autopilot/README.md`, `README.md`, `.claude/skills/README.md` —
  docs.
- At Ship: `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md`.

## Work order

1. **Stop on SIGTERM.** `run.py` installs a handler that raises `Terminated`, a
   `KeyboardInterrupt`, once: later SIGTERMs are ignored, so they can't cut
   off `run.md`. `call.py` kills the agent's process group on it, without the
   wait for a result. A project command is stopped as on Ctrl-C. The run ends
   with "Stopped by the user", as now. — test: `plan-stage.test.sh`: SIGTERM
   while an agent works, one that ignores SIGINT: the run exits 1 within a
   second, `run.md` is there and says who stopped it, and no agent is left.
   `preflight.test.sh`: SIGTERM during `setup`: the same, and the command is
   gone.
2. **Say only what matters.** `python3 .claude/autopilot/updates.py <output
   file>` follows a run's output. It prints a stage's line when the stage
   differs from the last one, and every `FAILED` line. When it starts on a
   file that has lines already, it prints only the latest update, so starting
   it again doesn't repeat the run. It exits at the `Used:` line. — test:
   `updates.test.sh`: a whole build gives one line per stage; a failed gate
   gives its line; rework gives `build` again; started halfway, it gives one
   line and goes on; it exits at the end of a finished, a stopped and a
   crashed run.
3. **The skill: a new brief.** `/autopilot` with a slug checks that brief, as
   now. With other text, or nothing on the default branch, it starts one:
   - The main checkout has to be on the default branch and clean, apart from
     an uncommitted `config.json`. Otherwise it says so and asks.
   - Number, slug and branch as the `sdlc` skill has them, the branch made
     from `origin/HEAD`.
   - The interview is `stages/1-brief.md`'s, except its handoff, with the
     readiness list applied to each answer. What doesn't suit the autopilot
     is said at once, with the regular process as the way on. An open
     question that stays is marked `Left to the planner:`, which the planner
     agent is told to decide by itself.
   - The project checks, then the commit of the brief alone, then back to
     the default branch.
   — test: none: instructions only.
4. **The skill: starting and following the run.** It asks "Start the run
   now?", with `run.usd` as the most it may cost. On no, the command, as now.
   On yes:
   - `run.py` as a background Bash task from the main checkout, never under
     the watcher, whose end would take the run with it.
   - A Monitor on `updates.py` with the task's output file, 30 minutes,
     started again if it expires while the run goes on. One short line to the
     user per update. A failed gate is normal: the runner sends it back to
     the agent. The session changes nothing in the stream meanwhile.
   - At the end, by the exit code: 0, the PR, its Assumptions and the printed
     next steps; 1, "When a run stopped", with the answer committed in the
     stream's worktree, then a question before the next start; 2, what
     `config.json` lacks.
   - Without a Monitor tool, only the end is reported.
   An existing brief that passes its check gets the same question. — test:
   none: instructions only.
5. **Docs.** The root README's steps 1 to 3 become one way in, with the
   terminal as the alternative. The autopilot's README: how SIGTERM differs
   from Ctrl-C, `updates.py`, the two facts about background tasks, and "A
   notification when a run ends" leaves "Not built". The `sdlc` skill's
   "Unattended" and the skills README name `/autopilot <what to build>`. —
   test: none: docs only.

## Assumptions

- **A run stopped from the session loses the cost of the turn it was in.**
  There is no time for the agent's result. Its tokens are counted, as after a
  crash. Ctrl-C in a terminal still gets the cost.
- **`updates.py` is a script, not a `grep` in the skill.** One line per stage
  needs memory of the last stage, which a pattern doesn't have, and a script
  can be tested.
- **The brief is written on its branch in the main checkout**, not in the
  worktree the run will use. A session may not be allowed to write outside its
  own folder.
- **The stage 1 file doesn't change.** The skill says what it adds and which
  part it leaves out.
- **Bootstrap still ends in the regular Stage 1.** The project's first brief is
  no candidate for an unattended run by default.

## Tests

- New: `.claude/autopilot/tests/updates.test.sh`.
- Updated: `plan-stage.test.sh`, `preflight.test.sh`, same directory.
- Failure cases: `updates.py` without a readable file → says so, exits 2.
- Verification command: all `*.test.sh`, in parallel: `git ls-files
  '*.test.sh' | xargs -P 5 -I{} sh -c 'bash {} >/dev/null 2>&1 || echo
  "FAILED: {}"'`

## Docs

- Update: `.claude/autopilot/README.md`, `README.md`,
  `.claude/skills/README.md`, `.claude/skills/sdlc/SKILL.md` (step 5).

## Proof

A live run in the CLI trial repo, with the changed files copied there. The
user takes part, since the interview needs them: a session there, started with
`/autopilot <a small feature>`. On Sonnet, capped at 3 USD; earlier ones cost
about 1. It opens a real draft PR.

1. That session: a new number, slug and branch from the description.
2. The interview raises the readiness points as it goes, and no check
   follows the commit.
3. `cat brief/<slug>.md` — no open question without an answer or `Left to the
   planner:`.
4. In the same session, asked for a visual redesign first — it points to the
   regular process.
5. The project checks come before the offer to start.
6. `git status -sb` in the main checkout at the offer — the default branch,
   and the offer names the cost.
7. After the yes — the run is listed as a background task.
8. The updates — one line per stage, and any failed gate.
9. The end — the address, the assumptions, the next steps.
10. A second brief with a decision left open on purpose — the run stops, the
    session explains it, commits the answer and asks before starting again.
11. A "no" to the offer — the command.
12. That second run, stopped as a background task — `run.md` is there, and
    `pgrep -af 'claude -p'` shows no agent of it.
13. `git diff origin/HEAD -- .claude/skills/sdlc/stages` — empty.
14. `grep -n '/autopilot' README.md .claude/autopilot/README.md
    .claude/skills/sdlc/SKILL.md` — the new way in.

**Done on 2026-12-22**, in `autopilot-trial-cli` (PR #6 there, 1.37 USD): 1, 2,
4 to 9, 13 and 14, with one rework after the verifier. Not done with a real
run: 10, 11 and 12, and an open question left to the planner in 3. 12 was tried
with a fake agent, stopped as a real background task.

## Version

**3.3.0**, minor: new capability that copies across cleanly. Changelog: Copy
for `.claude/autopilot/` (but its `config.json`), `.claude/skills/autopilot/`,
`.claude/skills/sdlc/SKILL.md`, `.claude/skills/README.md` and
`.claude/agents/autopilot-plan.md`. Merge by hand,
optional: `README.md`. Nothing for the `skeleton_only` list.
