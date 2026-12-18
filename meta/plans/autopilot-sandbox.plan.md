---
brief: meta/brief/autopilot-sandbox.md
branch: meta-autopilot-sandbox
date: 2026-12-17
---

# Run the autopilot's project code in a sandbox — Plan

## What the docs settled (brief, open questions)

Read on 2026-12-17 from code.claude.com (sandboxing, sandbox-reference,
sandbox-setup, settings-reference) and the `sandbox-runtime` README. Step 1
checked them against the installed tools: facts 20–27 in the autopilot
README. Where the tools differed from the docs, this section says so.

- **Claude Code** reads a `sandbox` block from `--settings`:
  - `enabled: true`, and `failIfUnavailable: true` so that a session whose
    sandbox can't start exits instead of running unsandboxed. The default is
    to fail open.
  - `allowUnsandboxedCommands: false` ignores the `dangerouslyDisableSandbox`
    retry. A `false` given through `--settings` outranks a project's `true`.
  - `filesystem.allowWrite`, `denyWrite`, `denyRead` (and `allowRead`).
  - `network.allowedDomains`, plus `strictAllowlist: true` so that a host
    outside the list is refused, not asked about. The docs scope
    `strictAllowlist` to "User or managed". Through `--settings` it works
    (fact 25).
  - `credentials.envVars` with `mode: "deny"` keeps a named environment
    variable from Bash commands. `credentials.preset: "standard"` (the
    default since 2.1.341) already hides `~/.ssh` and `~/.aws`.
  - The Read, Edit and Grep tools run outside the OS sandbox and follow
    permission rules only, so the deny list goes in as `Read(~/…)` deny
    rules too.
  - Linux and WSL2 need `bubblewrap` and `socat`. macOS needs nothing.
    Native Windows has no Bash sandbox.
- **`srt`** (`@anthropic-ai/sandbox-runtime`, 0.0.83 on npm):
  `srt --settings <file> -c <command>` (fact 21). Its file must have
  `network.deniedDomains`, even empty (fact 20). Its file has the same `network` and
  `filesystem` keys as Claude Code's `sandbox` block, so one policy can be
  written into both (open question 2). Writes, reads and network work the
  same way: no write outside `allowWrite`, no network outside
  `allowedDomains`, reads everywhere except `denyRead`.
  - On Linux it also needs `ripgrep`. `allowWrite` and `denyWrite` take
    literal paths only there, not globs.
  - It always blocks writes to `.git/hooks/`, `.git/config` and the shell
    rc files near the working directory. A worktree's git directory isn't
    near it, so the policy names those paths itself (open question 3).
  - Network goes through a proxy named in `HTTP(S)_PROXY`. A program that
    ignores those variables can't connect at all.
  - Commands can't create user namespaces, so Chromium's own sandbox fails.
    Playwright starts Chromium without it by default (open question 4).
  - **Linux has no violation report.** A refused write fails with EPERM
    ("Operation not permitted"), and a refused host fails at the proxy. srt
    doesn't print which rule did it (open question 5, below). Step 1
    found the words differ from the docs: a refused write prints `Read-only
    file system`, a refused host `CONNECT tunnel failed, response 403`, and
    a refused read is an empty folder, which looks like any missing file
    (fact 23). Agents get a `<sandbox_violations>` block naming the refusal
    (fact 26).

## Affected files

- `.claude/autopilot/sandbox.py` — new. Builds the run's policy from
  `config.json` and the worktree, writes it into the run directory as
  `sandbox-srt.json` and `sandbox-claude.json`, wraps a command for `srt`,
  checks the prerequisites and explains a sandboxed failure.
- `.claude/autopilot/config.py` — new optional keys: `sandbox` (true or
  false; absent means not decided yet), and, when `sandbox` is true,
  `network` (required then, a list of domains) and `writable` (optional,
  extra writable paths).
- `.claude/autopilot/run.py` — stops before preflight when `sandbox` is
  absent.
- `.claude/autopilot/config.json` — unchanged: it ships with no `sandbox`
  key, so every project starts undecided. `tests/config.json` gets
  `"sandbox": false`, and the sandbox tests set it to true.
- `.claude/autopilot/session.py` — `--settings <sandbox-claude.json>` on
  every agent session, and the deny rules.
- `.claude/autopilot/shell.py` — `run_command` takes the policy and wraps
  the command when it has one.
- `.claude/autopilot/gates.py`, `build_gates.py`, `sync.py`,
  `docs_stage.py`, `before.py`, `web_proof.py`, `proof.py` — pass the
  policy to every project command. `claude auth status` and
  `gh auth status` in preflight stay unwrapped: they read the very
  credentials the policy hides.
- `.claude/autopilot/preflight.py` — the prerequisites gate.
- `.claude/autopilot/summary.py` — "not sandboxed" in the PR body when
  `"sandbox": false`; preflight notes the sandbox, on or off, in `run.md`.
- `.claude/autopilot/tests/bin/srt`, plus fakes for `bwrap`, `socat` and `rg`
  — new. The fake `srt` logs its settings path and runs the command.
- `.claude/autopilot/tests/sandbox.test.sh` — new, every case of steps 2–8.
  `tests/drive.py` is unchanged: `Run` starts with no sandbox.
- `.claude/autopilot/README.md` — "Isolation and permissions", "Decisions",
  "Not built", "Checked against the CLI", and the gate table.
- `.claude/skills/autopilot/SKILL.md` — asks the sandbox question when
  `sandbox` is absent, installs what's missing on yes, and derives
  `network` and `writable` from the stack. Also: reading a stop caused by
  the sandbox.
- `README.md` — the sandbox as an optional prerequisite of the autopilot.

## The policy

Built by `sandbox.py` once per run, after preflight has the worktree:

- **allowWrite:** the worktree; the git directory it commits into, which is
  the main checkout's `.git` (`git rev-parse --git-common-dir`); the temp
  directory; each path in `writable`.
- **denyWrite:** `<common>/hooks` and `<common>/config`. A path in the
  main checkout's `.git` that git needs to commit stays open. A worktree's
  own `config.worktree` needs no rule: git reads it only once
  `extensions.worktreeConfig` is set in `<common>/config`, which is denied.
- **Tool rules:** the Read and Edit tools run outside the sandbox, so every
  denyRead path gets `Read(…)` and `Edit(…)` deny rules, and the two
  denyWrite paths get `Edit(…)` deny rules.
- **denyRead:** `~/.ssh`, `~/.aws`, `~/.azure`, `~/.config/gcloud`,
  `~/.config/gh`, `~/.gnupg`, `~/.netrc`, `~/.git-credentials`, `~/.npmrc`,
  `~/.pypirc`, `~/.docker`, `~/.kube`, `~/.claude`, `~/.claude.json`. These
  are literal paths, since Linux skips globs.
- **Environment:** `GH_TOKEN`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`,
  `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_SESSION_TOKEN` are
  left out of `srt`'s environment, and denied to agents through
  `credentials.envVars`. The `claude` process itself still gets them.
- **allowedDomains:** `network`, as written. Empty means none.

The two files carry the same lists. `sandbox-claude.json` adds `enabled`,
`failIfUnavailable`, `allowUnsandboxedCommands: false`, `strictAllowlist`
and the `permissions.deny` Read rules. The run directory is in the main
checkout's `.autopilot/`, which is not writable to the sandbox, so no agent
can edit its own policy.

## Work order

1. **Check the tools.** Install `bubblewrap`, `socat`, `ripgrep` and `srt`
   on this machine (the user runs the `sudo apt-get install` and
   `npm i -g`). Try each claim in "What the docs settled" with a
   throwaway settings file and `claude -p`/`srt` on Claude Code 2.1.351.
   Covers:
   - commit from a worktree under the policy;
   - `strictAllowlist` given through `--settings`;
   - `npm ci` and `pip install` through the proxy;
   - a Playwright test with its own server on localhost;
   - what a refused write and a refused host print.

   Record the results as new numbered facts under "Checked against the CLI".
   Update this plan in the same commit wherever a result differs from it. —
   test: none: findings only.
2. **Config keys, and the undecided stop.** `sandbox` optional, true or
   false. With `true`, `network` is required, a list of non-empty strings,
   and `writable` is optional, the same. With `false` or absent, neither is
   read. When `sandbox` is absent, `run.py` stops (exit 2) before
   preflight, before any lock or worktree: "This project hasn't decided
   whether the autopilot runs sandboxed. Run `/autopilot <slug>` to choose,
   or set `\"sandbox\"` in .claude/autopilot/config.json." — test:
   `sandbox.test.sh`: an absent `sandbox` stops with that message and
   creates no worktree; with `true`, a missing `network`, a non-list and an
   empty string each stop at load with the key named; a non-boolean
   `sandbox` stops.
3. **The policy files.** `sandbox.py` writes both files into the run
   directory from config and the worktree, as in "The policy". — test:
   `sandbox.test.sh` reads the written files of a fixture run: the
   worktree, the git common dir, temp and a `writable` entry are writable;
   hooks and config are denied; every deny-list path is there; the domains
   are as configured; the Claude file has the four settings and the Read
   rules.
4. **Agents sandboxed.** `session.py` passes
   `--settings <sandbox-claude.json>`. — test: `session.test.sh`: the fake
   claude's arguments carry `--settings` and the file's path; with
   `"sandbox": false` they don't.
5. **Runner commands sandboxed.** `run_command` and `proof.py` wrap each
   project command as `srt --settings <file> -c <command>`, with the
   environment variables above left out. Covers setup, Test, Lint, E2E,
   doc-check, the Proof entries and the before-shots. The auth checks stay
   unwrapped. Built as a setting `shell.py` holds for the run, set by
   preflight once the policy is written, so the ten or so functions between
   a stage and its command don't each pass the sandbox on. — test:
   `sandbox.test.sh`: across a fixture run that reaches ship, the fake
   `srt` log names each of setup, Test with E2E, Lint, a Proof entry and
   doc-check, and no `auth status`. The before-shots run through the same
   `run_command`, so they get no case of their own. `GH_TOKEN` set in
   the runner's environment is absent from what the fake srt's command
   sees.
6. **Preflight.** With `"sandbox": true`, preflight stops unless `srt` is on
   `PATH`, and, on Linux, `bwrap`, `socat` and `rg` too. The message names
   what is missing and the install command. On anything but Linux or macOS,
   it stops and names `"sandbox": false` as the way through. — test:
   `preflight.test.sh`: each missing tool stops with its name; with
   `"sandbox": false` none is needed. The tool check is a function
   `sandbox.py` exposes, so the skill's check in step 9 runs the same one
   (`python3 .claude/autopilot/sandbox.py` prints what's missing).
7. **Unsandboxed runs say so.** With `"sandbox": false` the run summary and
   the PR body carry one line: "This run was not sandboxed (`"sandbox":
   false` in `.claude/autopilot/config.json`)." — test:
   `ship-stage.test.sh`: the line is in the fake gh's PR body with it, and
   absent without it.
8. **A sandboxed failure explains itself** (brief item 6). When a wrapped
   command fails, the gate's message adds:
   - the lines of its output that read `Read-only file system` or
     `Operation not permitted` (a refused write), or `CONNECT tunnel
     failed` or `response 403` (a refused host), as printed, with the path
     or host they name;
   - one line pointing to `network` and `writable` in `config.json`.

   — test: `sandbox.test.sh`: a fake srt run that prints a `Read-only
   file system` line and
   exits 1 gives a gate message quoting the line and naming both keys; an
   ordinary failure doesn't get them.
9. **`/autopilot` asks, once per project.** When `sandbox` is absent from
   `config.json`, the skill asks before it gives the run command, as its
   own question: run this project's autopilot in a sandbox, yes or no,
   with one line on what each means.
   - **No:** it writes `"sandbox": false`.
   - **Yes:** it runs `sandbox.py`. It installs `srt` itself
     (`npm i -g @anthropic-ai/sandbox-runtime`, after asking). For
     bubblewrap, socat and ripgrep it gives the `sudo apt-get install`
     line (or `dnf`/`pacman`) for the user to run as `! <command>`, since
     it can't type a password. It checks again until nothing is missing.
     Then it writes `"sandbox": true`, with `network` derived from the
     stack (npm: `registry.npmjs.org`; pip: `pypi.org`,
     `files.pythonhosted.org`; Playwright: `cdn.playwright.dev`,
     `playwright.download.prss.microsoft.com`) and `writable` from the caches the setup command writes
     (`~/.npm`, `~/.cache/pip`, `~/.cache/ms-playwright`).
   - **Native Windows:** it doesn't ask. It says the sandbox isn't
     available there and writes `"sandbox": false`.

   The change to `config.json` is left uncommitted in the checkout the run
   starts from, where the runner reads it. The skill says to commit it on
   a branch with the next PR, so the choice holds for the team. — test:
   none: instructions only.
10. **Docs.** The autopilot README's sections: what is sandboxed, what
    isn't, the policy, and the gaps that remain:
    - reads elsewhere on the disk;
    - shared caches in `writable`;
    - the `claude` process itself;
    - programs that ignore the proxy.

    "Decisions" 1 changes. "Not built" keeps containers. The gate table
    adds the preflight gate. Also the repo `README.md`'s prerequisites and
    the `autopilot` skill: prerequisites, and reading a stop caused by the
    sandbox. — test: none: docs only.

## Assumptions

- **A `writable` list beside `network`.** The brief allows writes to the
  worktree, its git directory and temp. But `npm ci`, `pip install` and
  `playwright install` write caches under `$HOME`, so without this, setup
  fails on every stack. `/autopilot` fills it, and the README names the cost: a
  cache shared with the user's own work can be written by a run.
  Rejected: redirecting caches to a per-run folder through environment
  variables. It needs one variable per tool, and it downloads Playwright's
  browsers again on every run.
- **Credential environment variables are withheld too.** The brief names
  files. A token in the environment is the same secret, and four lines of
  policy cover it.
- **The deny list is fixed in `sandbox.py`.** The brief offers a
  `config.json` list for more. Left out until a project asks for it: one
  key fewer to merge downstream, and the fixed list covers the usual tools.
- **Item 6 is best effort on Linux.** srt reports nothing there, so the gate
  quotes what the command printed. That names the path or host when the
  program printed it, which refused writes and hosts usually do. A refused
  read can't be told from a missing file (fact 23), so it gets no note.
  The note, with its pointer to `network` and `writable`, comes only with a
  quoted line: on every failing test it would be noise, in the user's
  terminal and in the build agent's rework prompt alike.
- **Undecided is an absent key, not `null`.** The skeleton's `config.json`
  doesn't change at all, so an update has nothing to merge into a file the
  project owns. `run.py` stops rather than defaulting either way: a silent
  default to off is the status quo the brief means to end, and a default to
  on makes the autopilot fail on missing software it never asked about.
- **The question lives in `/autopilot`, not in `run.py`.** The runner is
  unattended and must never wait on input. `/autopilot` is already the step
  before every first run, and it can install and check things in
  conversation.
- **Bootstrap isn't changed.** A new project hasn't decided whether it will
  use the autopilot, which is the point of asking at first use.
- **The sandbox is used even with an empty `setup`.** It costs a process
  per command, and the tests are the code an agent wrote.

## Tests

- New: `.claude/autopilot/tests/sandbox.test.sh` (steps 2–8), with fakes
  `srt`, `bwrap`, `socat`, `rg` in `tests/bin`. The cases stayed in one file
  instead of spreading over `session.test.sh`, `preflight.test.sh` and
  `ship-stage.test.sh`, so the sandbox is tested in one place.
- Updated: `tests/config.json` says `"sandbox": false`, so every other test
  runs as before.
- Failure cases: undecided → `run.py` exits 2 and names `/autopilot`; bad
  config → load stops with the key; missing tool → preflight stops with its
  name and the install line; sandbox refusal → gate message with the quoted
  line and the config keys; unsupported OS → `sandbox.py` names
  `"sandbox": false` (not tested: the platform can't be faked).
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done`

## Docs

- Update: `.claude/autopilot/README.md`, `README.md`,
  `.claude/skills/autopilot/SKILL.md`, `meta/docs/` if anything there
  becomes untrue (checked at Ship).
- No `docs/`: the skeleton has none of its own.

## Proof

Run by hand on this machine with the real tools from step 1. The factory
trial repos the earlier proofs used no longer exist, locally or on GitHub,
so the targets are a small CLI repo and a small React repo with Playwright,
made from this branch and agreed with the user before the proof. A run
opens a draft PR there.

1. `python3 .claude/autopilot/run.py <a small brief>` in the CLI trial repo.
   The run reaches a draft PR, and the stream log shows
   `"sandbox_enabled":true` in each session's init event.
2. Same run: `srt --settings <run>/sandbox-srt.json sh -c 'cat ~/.ssh/*;
   echo exit $?'` prints a refusal.
3. `srt --settings <run>/sandbox-srt.json sh -c 'touch <common>/hooks/x;
   curl -sS https://example.com; echo exit $?'` — both refused, and
   `touch <worktree>/x` works.
4. With `sandbox` removed from `config.json`, `run.py` stops with the
   undecided message. With `"sandbox": true` and `srt` taken off `PATH`, it
   stops at preflight, naming it. With `"sandbox": false`, the PR body says
   the run was not sandboxed.
5. The React trial repo's run, with Playwright E2E and the before-shots,
   reaches a draft PR with screenshots on its proof page.
6. Remove `registry.npmjs.org` from `network` in the React repo and run
   again. Setup stops, with the refused host quoted and `network` named.
7. `/autopilot 00N-…` in a copy of the CLI trial repo with `sandbox`
   removed: it asks, and on yes reports nothing missing and writes `true`
   with `network`; on no it writes `false`. Checked by hand in a session.

## Version

**3.1.0.** New capability that copies across cleanly. No file a project
owns changes: `config.json` ships as it was, and the new keys are optional.
A project that never runs the autopilot is untouched. One that does is
asked once, at its next `/autopilot`, and installs software only if it says
yes. That is a question in a session, not hand work in an update, so it
isn't major under `meta/docs/versioning.md`. Changelog: Copy for the
autopilot and the skill. **Then:** none needed, but the entry says that
the next `/autopilot` asks the sandbox question, and that `run.py` started
directly stops until it's answered.

## Risks / rollback

- A too-narrow allowlist stops runs. `"sandbox": false` is the way back,
  and the PR then says so.
- A project that runs `run.py` from a script or a scheduled job, without
  `/autopilot`, stops at its first run after the update until the setting
  is written. The stop says exactly what to set.
- A Claude Code or srt release that renames a setting would quietly weaken
  the sandbox. `failIfUnavailable` and the preflight gate catch a missing
  sandbox, not a renamed key. The facts list records the version checked,
  as it does for the rest of the CLI.
