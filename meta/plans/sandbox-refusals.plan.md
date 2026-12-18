---
brief: meta/brief/sandbox-refusals.md
branch: meta-sandbox-refusals
date: 2026-12-18
---

# A sandbox refusal stops the run clearly and cleanly — Plan

## What the experiments settled (brief, open questions)

Tried on 2026-12-18 with `srt` 0.0.83, npm 11.19.0 and the React trial
repo's lockfile (159 packages), an empty cache and no allowed hosts.

- **Which host was refused: `srt` logs it.** With `SRT_DEBUG` set, it writes
  a line to stderr for each refusal, over HTTP, HTTPS and SOCKS alike:
  `[SandboxDebug] Connection blocked to registry.npmjs.org:443`, or `HTTP
  request blocked to example.org:80`.
- **That log can be kept out of the command's output.** `srt` hands its own
  stdout and stderr to the command. With `exec 2>&1` as the command's first
  line, all of the command's output goes to stdout, and stderr carries only
  what `srt` itself says. That includes its `Error: ...` lines when it can't
  start, which have to reach the user.
- **The stall is npm in a loop.** `npm ci` doesn't wait: it asks again at
  once, without end. It was refused 202,322 times in 280 seconds.
  `--fetch-retries=0` doesn't stop it. It does the same behind a bare proxy
  that answers 403, with no `srt`, so it is npm's bug. `npm view` (2
  refusals) and `pip` with `curl` (7) fail at once, as they should.
- **The loop shows quickly:** 1,000 refusals after 3 seconds.
- **SIGTERM to the process group is clean.** `srt` is gone in 0.03 seconds,
  also in the middle of the loop and when the command ignores SIGTERM,
  since the command's process namespace goes with it. No placeholder is
  left. SIGKILL left 12.
- **Trap: `srt` exits 0 on SIGTERM.** With SIGTERM instead of SIGKILL and
  nothing else changed, a command killed at its time limit would pass its
  gate.

## Affected files

- `.claude/autopilot/shell.py` — stops a command with SIGTERM, then SIGKILL;
  a stopped command never counts as passed; reads the refused hosts from
  `srt`'s log, names them, and stops a command that loops on one.
- `.claude/autopilot/proof.py` — its own time limit uses the same stop.
- `.claude/autopilot/tests/bin/srt` — the fake makes a placeholder, removes
  it on SIGTERM and exits 0, as the real one does, and can log refusals.
- `.claude/autopilot/tests/shell.test.sh` — new: `run_command` on its own,
  with short limits.
- `.claude/autopilot/tests/proof.test.sh` — a proof command that runs out of
  time.
- `.claude/autopilot/tests/sandbox.test.sh` — a run whose setup loops on a
  refused host.
- `.claude/agents/autopilot-plan.md` — don't fetch.
- `.claude/autopilot/README.md` — "The sandbox", and new sandbox facts.
- `.claude/skills/autopilot/SKILL.md` — the row on a refusal, reworded.
- `meta/plans/autopilot-sandbox.plan.md` — Proof 1's wording.
- At Ship: `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md`.

## Work order

1. **Stop a command cleanly.** `shell.py` gets one function that stops a
   process group: SIGTERM, up to 5 seconds for it to exit, then SIGKILL to
   whatever is left of the group. `run_command` uses it at the time limit
   and on Ctrl+C, and `proof.py` at its 5-minute limit. A command the runner
   stopped always reports -9, whatever it exited with: `red_gate` already
   reads a negative code as "didn't finish". — test: `shell.test.sh`: at the
   limit, the fake `srt`'s placeholder is gone and the exit code is negative;
   a command that ignores SIGTERM is dead afterwards, with and without the
   sandbox, and so is a child it left behind. `proof.test.sh`: a proof
   command that runs out of time fails its gate.
2. **Name the refused hosts.** In the sandbox, `run_command` sets
   `SRT_DEBUG`, puts `exec 2>&1` before the command, and sends `srt`'s
   stderr to a temporary file. When the command fails, the output it returns
   ends with, for example: `The sandbox refused these hosts:
   registry.npmjs.org. If the project needs them, add them to "network" in
   .claude/autopilot/config.json.` It is part of the output, so every caller
   shows it: gates, the red gate, the before shots. When `srt` couldn't start,
   its `Error:` lines are added instead. `refusal_note` still quotes the
   lines that read like a refusal: it is all there is for refused writes,
   and for proof commands, which keep stdout and stderr apart and so don't
   use the log. — test: `shell.test.sh`: a failed command names
   each refused host once, without its port; one that passes says nothing;
   no `[SandboxDebug]` line reaches the output; `srt`'s own error does.
3. **Cut the loop short.** While the command runs, `run_command` reads the
   log once a second. Once one host has been refused 1,000 times, it stops
   the command as in step 1, and the output says `stopped: it kept asking
   for registry.npmjs.org, which the sandbox refuses`, followed by step 2's
   line. — test: `sandbox.test.sh`: a run whose setup loops on a refused host
   stops within seconds, names the host and `network`, and leaves the
   worktree clean; the same command again gets past "the worktree is clean".
   `shell.test.sh`: a command refused a few times runs to its own end.
4. **The planner doesn't fetch.** `autopilot-plan.md`'s list of differences
   gains: skip the `git fetch`, since the runner has just fetched and the
   sandbox refuses it. `2-plan.md` is unchanged, so an interactive plan still
   fetches. — test: none: instructions only.
5. **Docs.** README: how a command is stopped, where the hosts come from,
   and as sandbox facts 28–30 the npm loop, the `SRT_DEBUG` log, and
   SIGKILL's leftovers with the exit code 0 on SIGTERM. The skill's row. The
   3.1.0 plan's Proof 1 says `"sandbox_enabled":true` in each session's init
   event instead of `--settings`; all 16 sessions of the two trial runs have
   it. — test: none: docs only.

## Assumptions

- **1,000 refusals of one host is a loop.** The other commands tried had at
  most 7. A command that tolerates refusals, such as a test suite with
  telemetry, goes on as before unless it passes 1,000 for one host. Not
  stopping at the first refusal is deliberate for that reason.
- **The limit is fixed in `shell.py`**, not a config key. The brief wants no
  new key.
- **The hosts are named for any failed command**, also when the refusal
  isn't why it failed. The line says what was refused, not that it's the
  cause.
- **The agents' sessions are left alone.** Claude Code's sandbox names
  refusals to the agent itself (fact 26), and its Bash tool has its own time
  limit. Whether killing a whole session leaves placeholders wasn't tried.
- **A changed log format in a later `srt`** loses the host's name and the
  early stop, nothing else: the 30-minute limit and the quoted output
  remain.

## Tests

- New: `.claude/autopilot/tests/shell.test.sh` (steps 1–3).
- Updated: `.claude/autopilot/tests/proof.test.sh` (step 1),
  `.claude/autopilot/tests/sandbox.test.sh` (step 3), and the fake `srt`.
- Failure cases: out of time → stopped, negative exit code, clean worktree;
  SIGTERM ignored → SIGKILL after 5 seconds; host refused → named with
  `network`; loop → stopped early; `srt` can't start → its own error shown.
- The limits are module constants that the tests shorten, as `drive.py` does
  with `GRACE_SECONDS`, so no test waits for a real one.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done`

## Docs

- Update: `.claude/autopilot/README.md`, `.claude/skills/autopilot/SKILL.md`,
  `meta/plans/autopilot-sandbox.plan.md` (step 5).

## Proof

Run by hand with the real `srt`. Items 1, 2 and 4 are in the React trial
repo, updated from this branch, with a new small brief committed on a branch
of its own. Items 1 and 2 cost nothing if setup stops the run as it should;
item 4 is a paid run, stopped after its plan stage.

1. With `registry.npmjs.org` out of `network` and `npm_config_cache` an
   empty folder: `python3 .claude/autopilot/run.py <slug>; echo "exit $?"` —
   stops at "setup works" in under a minute, names `registry.npmjs.org` and
   `network`, exit 1. `run.usd` is 0.05, in case setup passes.
2. `git -C <worktree> status --porcelain`, then the same command again —
   no files, and the second run reaches setup again.
3. `bash .claude/autopilot/tests/shell.test.sh` — 0 failed, the case of the
   ignored SIGTERM among them.
4. With the host back in `network`: `grep -c 'git fetch'
   <run>/01-plan.stream.jsonl` — only in the stage file the agent reads, not
   in a Bash call.
5. `grep -n sandbox_enabled meta/plans/autopilot-sandbox.plan.md` — in
   Proof 1.
6. `grep -n 'SRT_DEBUG\|SIGKILL' .claude/autopilot/README.md` — the new
   facts.
7. The verification command — no output. Item 1 is step 6 of the 3.1.0
   proof.

## Version

**3.1.1**, a patch: two fixes and a rewording that copy across cleanly, with
no new config key or tool. Changelog: Copy for `.claude/autopilot/` (but its
`config.json`), `.claude/agents/autopilot-plan.md` and
`.claude/skills/autopilot/SKILL.md`. Skip for `meta/`. Nothing to merge by
hand, and nothing on the `skeleton_only` list.
