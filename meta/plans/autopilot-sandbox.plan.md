---
brief: meta/brief/autopilot-sandbox.md
branch: meta-autopilot-sandbox
date: 2026-12-17
---

# Run the autopilot's project code in a sandbox — Plan

## What the docs settled (brief, open questions)

Read on 2026-12-17 from code.claude.com (sandboxing, sandbox-reference,
sandbox-setup, settings-reference) and the `sandbox-runtime` README. Step 1
checks each against the installed tools before anything relies on it.

- **Claude Code** reads a `sandbox` block from `--settings`:
  - `enabled: true`, and `failIfUnavailable: true` so that a session whose
    sandbox can't start exits instead of running unsandboxed. The default is
    to fail open.
  - `allowUnsandboxedCommands: false` ignores the `dangerouslyDisableSandbox`
    retry. A `false` given through `--settings` outranks a project's `true`.
  - `filesystem.allowWrite`, `denyWrite`, `denyRead` (and `allowRead`).
  - `network.allowedDomains`, plus `strictAllowlist: true` so that a host
    outside the list is refused, not asked about. The docs scope
    `strictAllowlist` to "User or managed". Whether `--settings` counts is
    for step 1.
  - `credentials.envVars` with `mode: "deny"` keeps a named environment
    variable from Bash commands. `credentials.preset: "standard"` (the
    default since 2.1.341) already hides `~/.ssh` and `~/.aws`.
  - The Read, Edit and Grep tools run outside the OS sandbox and follow
    permission rules only, so the deny list goes in as `Read(~/…)` deny
    rules too.
  - Linux and WSL2 need `bubblewrap` and `socat`. macOS needs nothing.
    Native Windows has no Bash sandbox.
- **`srt`** (`@anthropic-ai/sandbox-runtime`, 0.0.83 on npm):
  `srt --settings <file> <command…>`. Its file has the same `network` and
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
    doesn't print which rule did it (open question 5, below).

## Affected files

- `.claude/autopilot/sandbox.py` — new. Builds the run's policy from
  `config.json` and the worktree, writes it into the run directory as
  `sandbox-srt.json` and `sandbox-claude.json`, wraps a command for `srt`,
  checks the prerequisites and explains a sandboxed failure.
- `.claude/autopilot/config.py` — new keys: `network` (required, a list of
  domains), `writable` (optional, extra writable paths), `sandbox`
  (optional, default `true`).
- `.claude/autopilot/config.json`, `tests/config.json` — `"network": []`.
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
- `.claude/autopilot/summary.py`, `ship.py` — "unsandboxed" in the run
  summary and the PR body when `"sandbox": false`.
- `.claude/autopilot/tests/bin/srt`, plus fakes for `bwrap`, `socat` and `rg`
  — new. The fake `srt` logs its settings path and runs the command.
- `.claude/autopilot/tests/sandbox.test.sh` — new. Existing test files get
  cases where the brief items reach them.
- `.claude/autopilot/README.md` — "Isolation and permissions", "Decisions",
  "Not built", "Checked against the CLI", and the gate table.
- `.claude/skills/bootstrap/SKILL.md` — derives `network` and `writable`
  from the stack.
- `.claude/skills/autopilot/SKILL.md`, `README.md` — prerequisites, and a
  stopped run caused by the sandbox.

## The policy

Built by `sandbox.py` once per run, after preflight has the worktree:

- **allowWrite:** the worktree; the git directory it commits into, which is
  the main checkout's `.git` (`git rev-parse --git-common-dir`); the temp
  directory; each path in `writable`.
- **denyWrite:** `<common>/hooks` and `<common>/config`, and the
  worktree's own `.git/worktrees/<name>/config.worktree` if git made one. A
  path in the main checkout's `.git` that git needs to commit stays open.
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
2. **Config keys.** `network` required, a list of non-empty strings;
   `writable` optional, the same; `sandbox` optional boolean, default
   `true`. — test: `sandbox.test.sh`: a missing `network`, a non-list, an
   empty string and a non-boolean `sandbox` each stop at load with the key
   named.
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
   project command as `srt --settings <file> sh -c <command>`, with the
   environment variables above left out. Covers setup, Test, Lint, E2E,
   doc-check, the Proof entries and the before-shots. The auth checks stay
   unwrapped. — test: `sandbox.test.sh`: across a fixture run that reaches
   ship, the fake `srt` log names each of setup, Test, Lint, E2E, a Proof
   entry and a before-shot's setup, and no `auth status`. `GH_TOKEN` set in
   the runner's environment is absent from what the fake srt's command
   sees.
6. **Preflight.** With `sandbox` on, preflight stops unless `srt` is on
   `PATH`, and, on Linux, `bwrap`, `socat` and `rg` too. The message names
   what is missing and the install command. On anything but Linux or macOS,
   it stops and names `"sandbox": false` as the way through. — test:
   `preflight.test.sh`: each missing tool stops with its name; with
   `"sandbox": false` none is needed.
7. **Unsandboxed runs say so.** With `"sandbox": false` the run summary and
   the PR body carry one line: "This run was not sandboxed (`"sandbox":
   false` in `.claude/autopilot/config.json`)." — test:
   `ship-stage.test.sh`: the line is in the fake gh's PR body with it, and
   absent without it.
8. **A sandboxed failure explains itself** (brief item 6). When a wrapped
   command fails, the gate's message adds:
   - the lines of its output that read "Operation not permitted" or the
     proxy's refusal, with the path or host they name, as printed;
   - one line pointing to `network` and `writable` in `config.json`.

   — test: `sandbox.test.sh`: a fake srt run that prints an EPERM line and
   exits 1 gives a gate message quoting the line and naming both keys; an
   ordinary failure doesn't get them.
9. **Bootstrap fills the policy.** It derives `network` from the stack:
   - npm: `registry.npmjs.org`;
   - pip: `pypi.org`, `files.pythonhosted.org`;
   - Playwright's browser download hosts, as step 1 found them.

   It derives `writable` from the caches the setup command writes
   (`~/.npm`, `~/.cache/pip`, `~/.cache/ms-playwright`). It asks nothing,
   as for the rest of `config.json`. — test: none: instructions only.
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
  fails on every stack. Bootstrap fills it, and the README names the cost: a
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
  program printed it, which `EPERM` failures usually do. The pointer to
  `network` and `writable` is always given.
- **`network` is required, with no default.** A project taking this update
  has to decide its list, and a missing key stops the run with its name.
  That is the Merge by hand.
- **The sandbox is used even with an empty `setup`.** It costs a process
  per command, and the tests are the code an agent wrote.

## Tests

- New: `.claude/autopilot/tests/sandbox.test.sh` (steps 2, 3, 5, 8); fakes
  `srt`, `bwrap`, `socat`, `rg` in `tests/bin`.
- Updated: `session.test.sh` (4), `preflight.test.sh` (6),
  `ship-stage.test.sh` (7); `fixture.sh` puts the fakes on `PATH` and
  `"network": []` in the fixture config.
- Failure cases: missing tool → preflight stops with its name and the
  install command; bad config → load stops with the key; sandbox refusal →
  gate message with the quoted line and the config keys; unsupported OS →
  preflight stops naming `"sandbox": false`.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done`

## Docs

- Update: `.claude/autopilot/README.md`, `README.md`,
  `.claude/skills/autopilot/SKILL.md`, `.claude/skills/bootstrap/SKILL.md`.
- No `docs/`: the skeleton has none of its own.

## Proof

Run by hand on this machine with the real tools from step 1, against the
factory trial repos (`/projects/tests/factory-live/app`, CLI; `../web`,
React with Playwright), each synced to this branch's autopilot.

1. `python3 .claude/autopilot/run.py <a small brief>` in the CLI trial repo.
   The run reaches a draft PR, and the stream log shows `--settings`
   on each session.
2. Same run: `srt --settings <run>/sandbox-srt.json sh -c 'cat ~/.ssh/*;
   echo exit $?'` prints a refusal.
3. `srt --settings <run>/sandbox-srt.json sh -c 'touch <common>/hooks/x;
   curl -sS https://example.com; echo exit $?'` — both refused, and
   `touch <worktree>/x` works.
4. With `srt` taken off `PATH`: the run stops at preflight, naming it.
   With `"sandbox": false`, the PR body says the run was not sandboxed.
5. The React trial repo's run, with Playwright E2E and the before-shots,
   reaches a draft PR with screenshots on its proof page.
6. Remove `registry.npmjs.org` from `network` in the React repo and run
   again. Setup stops, with the refused host quoted and `network` named.
7. `bootstrap` instructions: read only. None — instructions; checked by
   reading the diff.

## Version

**4.0.0.** A repo taking it has to edit `.claude/autopilot/config.json`,
which is project-owned: add `network`, and `writable` for its stack.
Without that, every run stops at config load. It also has new tools to
install. Under `meta/docs/versioning.md`, hand work in a project-owned file
is major. Changelog: **Merge by hand** for `config.json`, saying what the
two keys mean. **Then:** install the prerequisites, and run
`python3 .claude/autopilot/run.py` once on a small brief to see the
allowlist holds.

## Risks / rollback

- A too-narrow allowlist stops runs. `"sandbox": false` is the way back,
  and the PR then says so.
- A Claude Code or srt release that renames a setting would quietly weaken
  the sandbox. `failIfUnavailable` and the preflight gate catch a missing
  sandbox, not a renamed key. The facts list records the version checked,
  as it does for the rest of the CLI.
