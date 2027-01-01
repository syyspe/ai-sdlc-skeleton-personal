# Changelog

What changed in each version of the skeleton, and how a repo made from it
takes the change. Newest first. Format and version scheme:
`docs/versioning.md`.

## 3.7.0 — 2027-01-01

The proof page keeps its before shots when a branch adds a source file with a
unit test. The unit test was copied onto the old code, where it can't compile,
so an E2E command that builds the app first failed there. A new optional key in
the autopilot's `config.json`, `e2e_files`, names the files to copy. Without
it, `test_files` is used, as before. When Playwright or pytest stops before it
runs any test, the page now says so and shows the output, where it used to say
that there was no test of that name. Bootstrap and the plugin's onboarding set
the key in projects with browser tests. Brief: `meta/brief/before-shots.md`.

Updating:
- Copy: `.claude/autopilot/` (but its `config.json`);
  `.claude/skills/bootstrap/SKILL.md`.
- Skip: `plugin/`, `meta/`.
- Then: only if `CLAUDE.md` has an `E2E:` command, add `e2e_files` to
  `.claude/autopilot/config.json`, with patterns for the folders that hold the
  browser tests and their helpers, such as `"e2e_files": ["e2e/*"]`. Do it
  after the copy: 3.6.0 stops on an unknown key. If Playwright's `webServer`
  builds the app, also give it `stdout: 'pipe'` in `playwright.config.ts`, so
  that the page shows why a build failed.

## 3.6.0 — 2026-12-28

A script for tests that run out of ports under WSL. Its mirrored networking
leaves Linux about 300 ephemeral ports, so tests that start servers fail a
random few with `EADDRINUSE`. `.claude/scripts/private-net.sh` runs a command
in a network namespace of its own, with Linux's full range and only loopback.
A project uses it by putting it in front of its test command; nothing changes
until it does. Stage 4 names the symptom and the script. Brief:
`meta/brief/private-ports.md`.

Updating:
- Copy: the new `.claude/scripts/`; `.claude/skills/sdlc/stages/4-ship.md`.
- Merge by hand: `README.md` — one new row for `.claude/scripts/` in the
  table of parts. If the project has replaced that table, leave the row out.
- Then: only if the project's tests fail this way, put
  `sh .claude/scripts/private-net.sh` in front of its test command. Not if
  its tests need the network.

## 3.5.1 — 2026-12-28

A session that follows an autopilot run now reports each step of the build. It
reported only the first, since it looked for a new stage and not a new step.
Followed again halfway, it now starts from the step the run is on. The test
and code halves of a step still share one update. Brief: none: trivial.

Updating:
- Copy: `.claude/autopilot/updates.py`; `.claude/autopilot/README.md`;
  `.claude/autopilot/tests/updates.test.sh`.

## 3.5.0 — 2026-12-23

Problems a stream comes across but didn't cause are no longer forgotten. Any
stage writes them in `brief/found-<branch>.md`. Stage 4 has a new step before
the PR that asks which should become briefs, writes those in the same PR and
deletes the file. With nothing found, it asks nothing. The autopilot records
them in the same file and lists them in its PR. A file that merges undecided is
named at the session start. Brief: `meta/brief/found-problems.md`.

Updating:
- Copy: `.claude/skills/sdlc/`; `.claude/hooks/session-start-check.sh` and its
  test; `.claude/autopilot/` (but its `config.json`), including the new
  `found.py`; the `autopilot-*` agents and `verifier.md` in `.claude/agents/`;
  `.claude/skills/autopilot/SKILL.md`; `brief/README.md`. Take the agents and
  `.claude/autopilot/` together: the runner expects a new field in the agents'
  reports.

## 3.4.0 — 2026-12-23

One way to split work that is too big for one stream. Stage 1 has a split step:
one brief per stream, and what they share in a temporary
`brief/split-<name>.md`, all in one backlog PR. A brief can name the streams
that have to merge before it starts, `needs: [007-csv-export]`, and
`streams.sh` says whether it is ready or what it waits for. The session start
and `/sdlc` offer only the ready ones, and the autopilot refuses one that is
waiting. No state is kept by hand. Brief: `meta/brief/split-streams.md`.

Updating:
- Copy: `.claude/skills/sdlc/`, including the new `stages/1-split.md` and
  `streams.test.sh`; `.claude/hooks/session-start-check.sh` and its test;
  `.claude/autopilot/` (but its `config.json`);
  `.claude/skills/autopilot/SKILL.md`; `.claude/skills/worktree/SKILL.md`;
  `.claude/skills/README.md`; `brief/TEMPLATE.md`; `brief/README.md`; the new
  `brief/TEMPLATE.split.md`. Briefs already written work as they are: one
  without `needs` waits for nothing.
- Then: if unstarted briefs name streams they depend on only in their text,
  add a `needs:` line to each, then run
  `bash .claude/skills/sdlc/streams.sh HEAD` to check it. Split documents the
  project already has can stay where they are.

## 3.3.0 — 2026-12-22

`/autopilot <what to build>` starts a new brief that is ready for an unattended
run in one go: it writes it with the user, holding each answer against what
the autopilot needs, and checks the project. Then it offers to start the run,
which goes on in the background of the session. The session reports each stage
and failed gate, and helps on when the run stops. `/autopilot <slug>` still
checks a brief that exists, and the command for a terminal still works.
Stopping the background task, or any SIGTERM, now ends a run cleanly. Brief:
`meta/brief/autopilot-brief.md`.

Updating:
- Copy: `.claude/autopilot/` (but its `config.json`), including the new
  `updates.py` and `tests/updates.test.sh`; `.claude/agents/autopilot-plan.md`;
  `.claude/skills/autopilot/SKILL.md`; `.claude/skills/sdlc/SKILL.md`;
  `.claude/skills/README.md`.
- Merge by hand: `README.md` — the autopilot section's first three steps
  (write the brief, check it, start the run) are now two: `/autopilot` with
  what to build, and a yes to its offer to start. The table's line for
  `.claude/skills/autopilot/` says so too. Optional: a repo that rewrote or
  dropped that section can leave it out.

## 3.2.0 — 2026-12-18

A finished autopilot run ends with what is left to do, with the stream's own
paths: read the PR and the proof page, try the change in the worktree, merge,
update the checkout, remove the worktree and the branch. While it builds, each
turn says what the step is and how far the build is: `build: The cap (step
6/8, test)`. A new optional key in `config.json`, `cleanup`, adds a project's
own command to the ending, for containers its tests leave behind. Brief:
`meta/brief/autopilot-output.md`.

Updating:
- Copy: `.claude/autopilot/` (but its `config.json`), including the new
  `finish.py`; `.claude/skills/autopilot/SKILL.md`; `plans/TEMPLATE.plan.md`,
  whose Work order steps now start with a short phrase. Plans already written
  work as they are.
- Merge by hand: `README.md` — a paragraph after the autopilot's "Read the PR"
  step says that the run prints the steps left to do. Optional.
- Then: if the project's commands use Docker Compose, consider setting
  `"cleanup"` in `.claude/autopilot/config.json`, for example `docker compose
  down --volumes --rmi local`. Only where nothing fixes the Compose project's
  name: otherwise it deletes your own development database.

## 3.1.2 — 2026-12-18

The autopilot's README has a Configuration section: every key of
`config.json`, and how to choose the model and effort of a stage. Before, the
model setting was mentioned only under "Not built", though it works. The root
README links to it. Docs only. Brief: none: trivial.

Updating:
- Copy: `.claude/autopilot/README.md`.
- Merge by hand: `README.md` — the last line of the autopilot section is now
  a "Configuring it" paragraph that links to the new section. Optional: a
  repo that rewrote or dropped that section can leave it out.

## 3.1.1 — 2026-12-18

A host missing from the autopilot's `network` list now stops a sandboxed run
in seconds, with the host named. Before, `npm ci` retried it without end
until the runner's 30-minute limit, and the message said only that it was
killed. A command the runner stops no longer leaves the sandbox's placeholder
files in the worktree, which blocked the next run. The autopilot's planner no
longer runs a `git fetch` that the sandbox refuses. Brief:
`meta/brief/sandbox-refusals.md`.

Updating:
- Copy: `.claude/autopilot/` (but its `config.json`), including the new
  `tests/shell.test.sh`; `.claude/agents/autopilot-plan.md`;
  `.claude/skills/autopilot/SKILL.md`.
- Then: if a sandboxed run was killed at its time limit before this version,
  its worktree may still have empty files such as `.bashrc`, `.gitconfig`
  and `.mcp.json`. Delete them, or the next run stops at "the worktree is
  clean".

## 3.1.0 — 2026-12-17

The autopilot can run a project's code in a sandbox: the agents' Bash
commands through Claude Code's own sandbox, and the commands the runner
runs itself (setup, tests, lint, E2E, proof) through `srt`. Inside it, code
writes only to the run's worktree and the caches the project allows, can't
read the usual credential stores or tokens, and reaches only the hosts
listed. Each project chooses, the first time `/autopilot` prepares a run;
until then `run.py` stops and points there. A project that never uses the
autopilot decides nothing and installs nothing. Brief:
`meta/brief/autopilot-sandbox.md`.

Updating:
- Copy: `.claude/autopilot/` (but its `config.json`), including the new
  `sandbox.py` and `tests/sandbox.test.sh`; `.claude/skills/autopilot/SKILL.md`.
- Merge by hand: `README.md` — Prerequisites gains a line for the sandbox's
  tools, needed only once a project chooses it, and the autopilot's "What
  it may do" paragraph now says the first `/autopilot` asks whether to
  sandbox. A repo that rewrote those parts just needs the two facts.
- Then: nothing before the next run. The next `/autopilot` asks whether to
  sandbox and writes `"sandbox"` into `.claude/autopilot/config.json`; on
  yes it installs what's missing (`srt`, and on Linux bubblewrap, socat and
  ripgrep) and fills `network` and `writable`. Commit that change with the
  next PR. A repo that starts `run.py` directly, from a script or a
  schedule, stops at its first run until `"sandbox"` is set.

## 3.0.1 — 2026-12-17

The onboard no longer fills the thresholds line in
`.claude/skills/simple-code/SKILL.md`. The marker doesn't claim that file,
so the edit made an onboarded repo's first `/skeleton-update` stop on it. A
repo's own limit goes in `CLAUDE.md`'s Conventions. Brief: none: trivial.

Updating:
- Skip: `plugin/`, which is skeleton-only. Nothing to do for a repo made
  from the template.
- Then: only in a repo onboarded with 3.0.0, if
  `.claude/skills/simple-code/SKILL.md` differs from the skeleton's
  (`git diff refs/skeleton/v3.0.0 -- .claude/skills/simple-code/SKILL.md`):
  move the limit it adds into `CLAUDE.md`'s Conventions, then take the
  skeleton's file back (`git checkout refs/skeleton/v3.0.0 --
  .claude/skills/simple-code/SKILL.md`). Or keep it and claim it on
  `project_owned`.

## 3.0.0 — 2026-12-17

A repo that already has code can take the skeleton: this repo is now a
plugin marketplace, and `/skeleton:onboard` installs the skeleton into an
existing repo. It checks first for a process the repo already follows,
never overwrites the repo's own files, merges `CLAUDE.md`,
`.claude/settings.json` and `.gitignore`, and fills the placeholders from
the code. The marker gains `declined`, the skeleton files an onboarded
project chose not to take, which `/skeleton-update` now skips. Nothing to
do for a repo made from the template except the README: major only because
the README gains a section about the skeleton that such a repo removes by
hand. Brief: `meta/brief/brownfield-onboard.md`.

Updating:
- Copy: `.claude/skills/skeleton-update/` (skips `declined` paths),
  `.claude/skills/bootstrap/SKILL.md` (deletes the new README section from
  a new project).
- Merge by hand: `README.md` — a new section, "Already have a repo with
  code?", before "Getting started with a new project". It is about the
  skeleton's plugin, not the project: remove it. Where the README has no
  "Getting started" section the merge conflicts; resolve it by keeping the
  project's side. No other change to the README.
- Skip: `.claude-plugin/` and `plugin/`, which are skeleton-only, and
  `meta/`.

## 2.0.0 — 2026-12-17

A project can update itself from the skeleton: `/skeleton-update` says how
far behind it is, and takes it to a newer version on a branch, as one PR.
It copies what the project hasn't changed, merges into the files the project
owns, and asks about every other local change. The marker gains
`project_owned`, the files the project has made its own. Major because the
first update needs hand work: copying the skill in, and deciding which
local differences are deliberate.
Brief: `meta/brief/skeleton-update.md`.

Updating:
- Copy: `.claude/skills/skeleton-update/` by hand, before anything else.
  A repo at 1.1.x has no update skill yet, so the 1.1.x → 2.0.0 update is
  the first one it runs. From then on it updates itself.
- Merge by hand: `README.md` — in the layout table, the
  `.claude/skeleton.json` row says the marker also records which skeleton
  files the project owns, and a `.claude/skills/skeleton-update/` row
  follows it. A repo whose table is its own just needs the new row.
- Skip: `meta/` and `.claude/skills/meta/`, which are skeleton-only.
- Then: run `/skeleton-update`. Its first run starts `project_owned` from
  this version's list and asks which other local differences are
  deliberate. It applies the rest of this version:
  `.claude/skills/bootstrap/SKILL.md`, `.claude/skills/README.md`, the
  marker, and this merge.

## 1.1.1 — 2026-12-17

The autopilot's tests use a config of their own. They copied the project's
`.claude/autopilot/config.json` into every test fixture, so in a project
with a non-empty `setup` most of them failed (333 failures with
`"setup": "test -f .env"`), and tests that change `setup` silently changed
nothing. Brief: none: trivial.

Updating:
- Copy: `.claude/autopilot/tests/fixture.sh`,
  `.claude/autopilot/tests/config.json`.
- Don't touch the project's own `.claude/autopilot/config.json`: the tests no
  longer read it, apart from `session.test.sh` checking that it's valid.
- Then: set `version` in `.claude/skeleton.json` to 1.1.1, and run
  `.claude/autopilot/tests/*.test.sh` with the project's config in place.
  No `FAIL` lines.

## 1.1.0 — 2026-12-17

The skeleton has a process for changing itself: the `meta` skill, with its
work recorded in `meta/`. It also has a version and this changelog. New
projects get a version marker, `.claude/skeleton.json`. In the skeleton
itself, the session start no longer pushes the session into bootstrap.
Brief: `meta/brief/process.md`.

Updating:
- Copy: `.claude/skeleton.json`, `.claude/hooks/session-start-check.sh`,
  `.claude/hooks/session-start-check.test.sh`,
  `.claude/skills/bootstrap/SKILL.md`.
- Merge by hand: `README.md` — the layout table gains a
  `.claude/skeleton.json` row. Delete the "Maintaining this skeleton itself"
  section if the repo still has it; bootstrap now deletes it from new
  projects.
- Skip: `meta/` and `.claude/skills/meta/`, which are skeleton-only.
- From here on, each version is tagged `v<version>` in the skeleton repo.
- Then: a repo made before 1.1.0 has no marker until it copies
  `.claude/skeleton.json`. After that, the marker says 1.1.0, which is true
  only once everything between the repo's fork point and 1.1.0 is in.
  Finding that fork point is the update skill's job
  (`meta/brief/skeleton-update.md`).

## 1.0.0 — 2026-12-15

The baseline: the skeleton as of `b8125c0` (PR #48, renaming the software
factory to autopilot). It has no version marker of its own, since
`.claude/skeleton.json` arrived in 1.1.0.
