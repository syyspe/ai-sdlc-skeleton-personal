---
slug: sandbox-refusals
branch: meta-sandbox-refusals
date: 2026-12-18
---

# A sandbox refusal stops the run clearly and cleanly

## Problem

The live proof of 3.1.0 (`meta/plans/autopilot-sandbox.plan.md`, Proof) ran
on 2026-12-18. Sandboxed runs reached draft PRs in a CLI repo and a React
repo, but step 6, a refused npm registry, failed and showed two bugs:

- **The refusal looks like a hang.** With `registry.npmjs.org` left out of
  `network` and an empty npm cache, `npm ci` got its 403s within about
  150 ms but didn't exit. Some requests stalled for about 155 seconds. The
  runner killed setup at its 30-minute limit and said only "killed after 30
  minutes". It named neither the host nor `network`. npm's own lines at
  `--loglevel http` read `GET 403 https://registry.npmjs.org/...`, which
  `refusal_note` in `shell.py` doesn't match, and at the default log level
  nothing about the refusal was printed before the kill.
- **The kill leaves files behind.** `run_command` sends SIGKILL, so `srt`
  can't remove the placeholder files it makes in the worktree (`.bashrc`,
  `.gitconfig`, `.mcp.json`, `.vscode` and others). Reproduced in a scratch
  repo: SIGKILL leaves them, SIGTERM and a normal exit don't. The message
  says to run the same command again, and that run should then stop at "the
  worktree is clean" (expected from the code, not run).

Also seen: the planner runs `git fetch origin`, and the sandbox refuses
`github.com` in every run. Harmless, since the runner fetches in preflight,
but it's noise in each plan session.

Why now: 3.1.0 is tagged, and a missing host is the likeliest mistake in a
project's first sandboxed run.

## What done looks like

1. When setup needs a host that isn't in `network`, the run stops with a
   message that names the host and says to add it to `network`. That holds
   for npm with an empty cache, and it takes minutes at most, not 30.
2. A command the runner kills at its time limit leaves no `srt` placeholder
   files in the worktree, so the same command can be run again.
3. A command that ignores SIGTERM is still killed.
4. The autopilot's planner doesn't fetch from origin. An interactive plan
   stage still does.
5. The 3.1.0 plan's Proof says what the stream log really shows:
   `sandbox_enabled` in each session's init event, not `--settings`.
6. `.claude/autopilot/README.md` records the npm stall and the SIGKILL
   leftovers with the other sandbox facts.
7. Items 1 to 3 have tests, and step 6 of the 3.1.0 proof passes live.

## Approach

- Killing: SIGTERM to the process group, a short wait, then SIGKILL.
- Naming the host: the plan chooses. See Open questions.
- Planner: say in the autopilot's plan agent that the runner has fetched.

Rejected: adding `github.com` to every project's `network`. An open host
weakens the limit, and nothing needs it.

**Downstream cost:** none expected beyond copying the changed files. No new
config key and no new tool, so a patch version, 3.1.1.

**`skeleton_only`:** nothing.

## Out of scope

- The 3.1.0 proof's other unfinished steps: 4c (the unsandboxed line in a
  live PR) and 7 (`/autopilot` asking the question). They need no change.
- Cleaning up when `run.py` itself gets a SIGTERM. It leaves the running
  command orphaned; a Ctrl+C should clean up (from the code, not run).

## Open questions

- How does the runner learn which host was refused when the tool doesn't
  say? Candidates: a log of refusals from `srt`, if it has one; or checking
  before setup that known hosts are reachable, which needs a way to know
  which hosts a project's setup uses.
- How is the stall cut short? The stall's cause isn't known: it may be npm,
  or `srt`'s proxy handling of many refused connections.
