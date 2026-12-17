---
slug: autopilot-sandbox
branch: meta-autopilot-sandbox
date: 2026-12-17
---

# Run the autopilot's project code in a sandbox

## Problem

The autopilot runs unattended, and everything it runs has the user's account,
files and network. Its README says so: "A worktree is not a sandbox." Two
kinds of process run the project's code:

- the agents, whose Bash commands run as the user, kept in check only by
  `auto` permission mode, the denied tools and a fake push address;
- the runner itself, which runs `setup`, the tests, lint, the Proof commands
  and the before-shots (`shell.py`'s `run_command`) on the host. The tests it
  runs are ones an agent wrote one step earlier, so sandboxing only the agents
  would leave half of it open.

A test or a dependency that reads `~/.ssh`, calls out to an unknown host or
writes outside the worktree would do so unseen. The autopilot is meant to be
started and left, which makes this the gap to close before it is used on
anything that matters.

## What done looks like

1. Every agent session runs with Claude Code's built-in sandbox on, passed
   through `--settings`. Its Bash commands and their children can write only
   to the worktree, the git directory it commits into and temp. Nothing in
   the session can turn the sandbox off for one command (no unsandboxed
   fallback).
2. Every command the runner runs on the project's code goes through the same
   sandbox engine, `srt` from `@anthropic-ai/sandbox-runtime`, with the same
   policy: `setup`, Test, Lint, E2E, Proof commands and the before-shots,
   whichever stage runs them (preflight, build, sync, proof, docs). The
   runner's own `git` and `gh` calls stay outside it, since pushing and
   opening the PR are the runner's job.
3. One policy, written once by the runner and given to both:
   - **Writes:** the worktree, the git directory it commits into and temp.
     In that git directory, `hooks/` and `config` stay read-only, so an agent
     can't plant something that runs later in the user's own checkout.
   - **Reads:** everything except a fixed list of places that hold secrets:
     `~/.ssh`, `~/.aws`, `~/.config/gh`, `~/.gnupg`, `~/.netrc`, `~/.docker`,
     `~/.kube`, `~/.claude`, and others the plan finds. A `config.json`
     list adds more. The agents' own Read, Edit and Grep tools, which run
     outside the OS sandbox, get the same list as deny rules.
   - **Network:** only the domains in a new `"network"` list in
     `config.json`, filled when the project chooses the sandbox. An empty
     list means no network.
4. **Each project decides, and not before it uses the autopilot.**
   `config.json` gets a `"sandbox"` setting that ships unset. A project
   that never runs the autopilot never decides, and installs nothing.
   - The first time a run is prepared with `/autopilot <slug>` and
     `"sandbox"` is unset, the skill asks the user whether to sandbox the
     project's runs, and writes the answer into `config.json`.
   - Only on yes does it check the prerequisites (bubblewrap, socat and
     ripgrep on Linux and WSL2, `srt` anywhere) and install what's missing.
     It runs what it can itself, and hands the user the commands that need
     `sudo`. It then fills `"network"` (and `"writable"`) from the
     project's stack.
   - `run.py` started directly with `"sandbox"` unset stops before any
     agent starts, and points to `/autopilot` or the setting. It never
     guesses either way.
   - With `"sandbox": true`, preflight stops a run whose prerequisites are
     missing and says what to install. This covers a teammate's machine
     after the setting was committed.
   - With `"sandbox": false`, the run goes on as today, and its log and PR
     body say it was unsandboxed.
5. The choice is changed by editing `config.json`, or by setting it back
   to unset, which makes the next `/autopilot` ask again.
6. A gate that fails because the sandbox refused something says so, naming
   the path or domain, so the user knows whether to widen the policy or the
   code was doing something it shouldn't.
7. The autopilot README's "Isolation and permissions", "Decisions" and "Not
   built" sections, the repo `README.md`'s prerequisites and the `autopilot`
   skill say what the sandbox covers and what it doesn't. New entries under
   "Checked against the CLI" record what the build learned about the
   sandbox's settings and `srt` on the CLI version it was tried on.

## Approach

One policy for both kinds of process, built from `config.json` at the start
of a run and written to the run directory. It becomes:

- a sandbox settings block plus Read/Edit deny rules, given to `claude -p`
  with `--settings`, alongside the flags `session.py` already passes;
- an `srt` settings file, with `run_command` wrapping each project command as
  `srt --settings <file> <command>`, when the sandbox is on.

`auto` permission mode, the denied tools and the push rewrite stay as they
are. The sandbox is a second layer, not a replacement.

Rejected:

- A container per run: the strongest isolation, but it needs an image per
  stack, credentials passed into it and Docker as a prerequisite. It stays
  listed as later work.
- An ephemeral machine (GitHub Actions or a VM): a different way of running
  the autopilot more than a sandbox, and it needs an API key in place of the
  user's subscription login.
- Sandboxing the agents only: the runner runs the agents' tests itself, so
  it would leave the same code running unsandboxed one gate later.
- Denying all of `$HOME` to reads: every stack would have to list its
  toolchain folders (nvm, pyenv, caches), or setup breaks.

**Downstream cost.** Nothing at update time. The new settings are
optional, and the files that change copy across cleanly. A project that
uses the autopilot answers one question at its next `/autopilot`, and
installs the prerequisites only if it chooses the sandbox. A project that
doesn't use the autopilot is untouched. Native Windows has no sandbox, so
there the skill says so and records `"sandbox": false` instead of asking.

**skeleton_only:** nothing. The sandbox ships to every project, and this
brief and its plan are in `meta/`, which is already on the list.

## Out of scope

- Containers, VMs and remote runs.
- Sandboxing interactive sessions. This covers the autopilot only. A project
  can turn on the sandbox in its own settings any time.
- Sandboxing the runner's own `git` and `gh` calls.
- The open push-rule gaps the README lists (`gh` through `sh -c`, a remote
  with its own `pushurl`). The network allowlist may close them, as
  `github.com` won't be on it, and the plan should say whether it does, but
  fixing them some other way is not part of this.

## Related streams

None in flight.

## Open questions

- The exact setting names for the built-in sandbox on the current CLI
  (2.1.351): turning it on, turning off the unsandboxed fallback, the network
  allowlist, filesystem write and read rules. The plan checks them against
  the CLI before relying on them, as the README's facts list does.
- Whether `srt`'s settings file takes the same shape as Claude Code's
  sandbox block, so one policy can be written once and given to both, or
  needs translating.
- Whether a worktree can commit with only its own `.git/worktrees/<name>`
  plus the shared object store and refs writable, so the rest of the common
  git directory stays read-only.
- Whether E2E runs (Playwright starting a browser and a local server) work
  inside the sandbox on Linux, and what they need allowed (localhost ports,
  `/dev/shm`).
- How a sandbox refusal shows up in a command's output, so a gate can tell
  it apart from an ordinary failure (item 6).

---

**Next stage:** the plan, `meta/plans/autopilot-sandbox.plan.md`.
