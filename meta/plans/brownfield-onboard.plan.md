---
brief: meta/brief/brownfield-onboard.md
branch: meta-brownfield-onboard
date: 2026-12-17
---

# A plugin that onboards an existing repo onto the skeleton — Plan

## Affected files

- `.claude-plugin/marketplace.json` — new: this repo as a marketplace,
  `ai-sdlc-skeleton`, listing one plugin, `skeleton`, from `./plugin`.
- `plugin/.claude-plugin/plugin.json` — new: name `skeleton`, `version` equal
  to `.claude/skeleton.json`'s, `repository` equal to its `source`.
- `plugin/skills/onboard/SKILL.md` — new: `/skeleton:onboard`, the flow.
- `plugin/skills/onboard/adoption.md` — new: how to write `sdlc-adoption.md`.
- `plugin/skills/onboard/fill.md` — new: filling the placeholders from the
  code.
- `plugin/scripts/onboard.py` — new: the deterministic part, subcommands
  `check`, `install`, `merge-settings`, `merge-gitignore`, `marker`.
  Split as `onboard.py` (the commands), `tree.py` (the tag, the skeleton's
  file list, the default declines) and `merge.py` (settings.json and
  .gitignore), each under the `simple-code` limit.
- `plugin/scripts/onboard.test.sh` — new: a throwaway skeleton with a tagged
  version and brownfield repos made beside it; each subcommand run against
  them.
- `plugin/README.md` — new: install and use.
- `.claude/skeleton.json` — `skeleton_only` gains `.claude-plugin/` and
  `plugin/`.
- `.claude/skills/skeleton-update/classify.py`, `skeleton.py`,
  `update.test.sh`, `SKILL.md` — a new marker list, `declined` (below).
  `update.py` needs no change: `finish` already keeps the marker's keys it
  doesn't rewrite.
- `README.md` — a short section before "Getting started with a new
  project": an existing repo installs the plugin and runs
  `/skeleton:onboard`.
- `.claude/skills/bootstrap/SKILL.md` — Step 8 deletes that section from a
  new project's README, as it deletes "Maintaining this skeleton itself".
- `.claude/skills/meta/SKILL.md` — Ship's version step also sets
  `plugin.json`'s `version`.
- `meta/docs/versioning.md` — `declined`; the plugin's version follows the
  skeleton's.
- `meta/docs/plugin.md` — new: how the marketplace and plugin are laid out,
  and why the plugin is an installer.

## How it works

**Getting the skeleton (brief, open question 2).** The onboard fetches the
skeleton's tag into the target repo, as `/skeleton-update` does:
`git fetch <source> +refs/tags/v<version>:refs/skeleton/v<version>`, where
`<version>` and `<source>` are `plugin.json`'s `version` and `repository`.
Every file it installs comes from `git show`/`git checkout` on that ref.
So what it installs is the tagged skeleton, never the plugin's own copy,
whatever the plugin cache holds. The plugin stays a normal plugin under
`plugin/`. A later `/skeleton-update` finds the ref already there. The
source can be overridden by `SKELETON_ONBOARD_SOURCE` (tests only).

**What gets installed.** Every file at the tag except:

- `skeleton_only` paths;
- the marker, which `marker` writes;
- the default declines: `.claude/skills/bootstrap/` (for new projects only),
  `LICENSE` and `SECURITY.md` (the skeleton's own), `README.md` (the project
  has its own), `.github/dependabot.yml` (the project's ecosystems, not the
  skeleton's), and `.github/workflows/claude-review.yml` unless the user
  takes it at the end;
- clashes: any path the target already has. `install` never writes one.

**`declined`, a new marker list.** A path the project chose not to take.
`/skeleton-update` skips it (`skip`, "the project declined it") and `check`
passes over it, so `finish` isn't blocked by files the project never had.
`finish` keeps the local list. Bootstrapped projects have no such list and
behave as before.

**Clashes, in the skill:**

| Path | What happens | Marker |
|---|---|---|
| `CLAUDE.md` | Claude merges: the skeleton's sections give the structure, every project line is kept, in the matching section or a section of its own | `project_owned` (already listed) |
| `.claude/settings.json` | `merge-settings`: each skeleton hook command not already present is added under its event and matcher. Nothing of the project's is removed or reordered | `project_owned` |
| `.gitignore` | `merge-gitignore`: skeleton lines the project lacks are appended under a comment | `project_owned` (already listed) |
| anything else | asked: take the skeleton's (`git checkout`), keep the project's, or rename the project's (then install the skeleton's) | take: none. keep, merged with the skeleton's: `project_owned`. keep as the project's own: `declined` |

**Detection (`check`).** Read-only. It refuses, exit 2, and writes nothing:
not a git work tree; uncommitted changes (the onboard's diff has to be
reviewable on its own); a `.claude/skeleton.json` already there (point to
`/skeleton-update`); the skeleton itself (origin is the source). It exits 1
when the tag can't be fetched. Otherwise it prints:

- process signals: each path present from the brief's list —
  `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE*`,
  `.github/ISSUE_TEMPLATE/`, `CODEOWNERS` (root, `.github/`, `docs/`),
  `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `.cursorrules`,
  `.github/copilot-instructions.md`, folders named `adr`, `adrs`,
  `decisions`, `rfcs`, `design`, `docs/`, `brief/`, `plans/`, and
  `.github/workflows/` (for Claude to read for branch, label or release
  rules);
- clashes: skeleton paths at the tag the target already has;
- what `install` would write, and what it declines by default.

The script only finds candidates. Claude reads them and judges which
describe a process, then reports those with their paths.

## Work order

1. Red: `update.test.sh` cases for `declined`: `plan` skips a declined path
   the skeleton changed; `check` passes over a declined path that is
   missing or differs; `finish` keeps the local `declined` list.
2. `declined` in `skeleton.py` (read from the marker, default empty) and
   `classify.py` (skip before every class but skeleton-only; left out of
   `differences`). `finish` keeps it already. `skeleton-update`'s
   `SKILL.md` table gains the row. — test: step 1's cases pass.
3. Red: `onboard.test.sh`, its fixture, and a first case: `plugin.json`'s
   `version` and `repository` equal `.claude/skeleton.json`'s `version` and
   `source` in this repo.
4. `.claude-plugin/marketplace.json`, `plugin/.claude-plugin/plugin.json`,
   and `.claude-plugin/` and `plugin/` on `skeleton_only`. — test: step 3's
   case passes.
5. Red, then `onboard.py check` (`tree.py`). — test: cases for each refusal
   (not git, dirty, has a marker, is the skeleton), a missing tag (exit 1),
   signals listed for a repo with `CONTRIBUTING.md`, `AGENTS.md` and an
   `adr/`, none for a bare repo, clashes listed for a repo with its own
   `CLAUDE.md` and `.claude/settings.json`.
6. Red, then `onboard.py install`. — test: in a bare repo every installable
   file is written as the tag has it, hooks keep their executable bit; no
   `skeleton_only` path, no default decline, no marker; in a repo with its
   own `CLAUDE.md`, that file is untouched and listed as a clash.
7. Red, then `merge-settings` and `merge-gitignore` (`merge.py`). — test: a
   project `settings.json` with its own hook and permissions keeps both and
   gains every skeleton hook; run twice, nothing is added twice; a project
   `.gitignore` gains only the lines it lacked, once.
8. Red, then `onboard.py marker --owned <path>... --declined <path>...`. —
   test: the marker has the tag's `version`, `source` and `skeleton_only`,
   the tag's `project_owned` plus the given paths, `declined` as the
   default declines plus the given paths; `.claude/.bootstrapped` is
   written; `update.py status` in the onboarded fixture says it is up to
   date.
9. The skill: `SKILL.md`, `adoption.md`, `fill.md`. — test: none,
   instructions only. The flow:
   1. `check`. On a refusal, say why and stop.
   2. If Claude judges any signal a process: report them with paths, and
      ask: write `sdlc-adoption.md` (per `adoption.md`: what the sdlc
      changes, adds and retires against what was found, uncommitted at the
      root), stop so the user compares by their own means (writes nothing),
      or go on. After `sdlc-adoption.md` is written, stop and ask again
      whether to go on.
   3. `install`, then each clash as in the table, one at a time.
   4. Fill from the code per `fill.md`: `CLAUDE.md` (commands, stack,
      architecture; `Errors:` and `Logging:` only where the code already
      follows a pattern, otherwise left as shipped), the three project
      hooks, `.claude/autopilot/config.json` (bootstrap's Step 8 rules for
      it), `REVIEW.md`'s excluded paths. Every value from a file read; ask
      one question for each that can't be found.
   5. Offer the CI review workflow. Taken: `git checkout` it, and it leaves
      the declines.
   6. `marker` with what was kept and declined.
   7. Report what was written, merged, kept and declined, what is still a
      placeholder, and that the hooks take effect in the next session.
      Offer `/document-baseline`. Say to review and commit on a branch.
      Commit nothing.
10. `plugin/README.md`, the `README.md` section (and bootstrap deleting
    it), the meta skill's Ship step, `meta/docs/versioning.md`, `meta/docs/plugin.md`. — test: none,
    docs.

## Assumptions

- **Bootstrap and onboard don't share their fill steps** (brief, open
  question 1). Bootstrap asks about a project that doesn't exist; onboard
  reads one that does. What they share is the list of placeholders, which
  is short, and a shared file would ship to every project for one reader in
  a skeleton-only plugin. So `fill.md` lives in the plugin, and nothing new
  reaches downstream from it.
- **The tag is fetched, not read from the plugin's cache** (brief, open
  question 2). It gives git's exact file list and modes, is testable against
  a local fixture, and doesn't depend on what the plugin cache keeps. It
  needs the network and the version's tag, which the plugin install already
  needs. Between a merge and its tag, `check` exits 1 saying the tag isn't
  there yet.
- **Testing** (brief, open question 3): the scripts carry everything that
  can go wrong silently (never overwriting, the merges, the marker), and
  are tested; the skill is instructions and has no test, as for every
  skill. The end-to-end run is a Proof entry, by hand.
- **A kept file goes on `declined` when it is wholly the project's own, and
  on `project_owned` only when it merges the skeleton's.** This refines
  brief item 4. A later update three-way merges a `project_owned` file
  against the skeleton's version, which a file that never came from the
  skeleton can't take: every update would conflict.
- **`declined` is new and ships.** The update has to skip files the project
  never took, and no existing list says that: `skeleton_only` is replaced
  by the target's on `finish`, and a missing `project_owned` file is copied
  in.
- **The onboard refuses a dirty tree**, so its diff is the only change to
  review. It leaves its files staged or in the working tree, uncommitted.
- **Plugin name `skeleton`, marketplace `ai-sdlc-skeleton`**, so the command
  is `/skeleton:onboard`. A fork such as the team skeleton keeps the names
  and sets its own `repository`.
- **3.0.0, major** (was 2.1.0 until the build). `README.md`'s new section
  is about the skeleton, so a downstream project has to remove it by hand:
  in a README that kept the template's "Getting started" section it merges
  cleanly and has to be deleted, and in one that rewrote it, it conflicts.
  That is hand work
  in a project-owned file. The rest copies cleanly: `skeleton-update`
  gains `declined`, bootstrap deletes the section from new projects, and
  the plugin is skeleton-only.

## Tests

- New: `plugin/scripts/onboard.test.sh` — steps 3, 5, 6, 7 and 8.
- Updated: `.claude/skills/skeleton-update/update.test.sh` — step 1.
- Failure cases: `check` exits 2 for the caller's state (not git, dirty, has
  a marker, is the skeleton) and 1 when the tag can't be fetched; every
  other subcommand runs `check`'s refusals first, except that `merge-*` and
  `marker` accept the tree `install` left. A failure writes nothing.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done`

## Docs

- Update: `meta/docs/versioning.md` — `declined`, and the plugin's version.
- New: `meta/docs/plugin.md`.

## Proof

Commands to run by hand.

1. `claude plugin validate . && claude plugin validate plugin` — the
   marketplace and plugin are valid; `jq .version
   plugin/.claude-plugin/plugin.json .claude/skeleton.json` shows one
   version twice.
2. In a scratch clone of a public repo with no Claude setup, after the tag
   exists: `/plugin marketplace add syyspe/ai-sdlc-skeleton-personal`,
   `/plugin install skeleton@ai-sdlc-skeleton`, then `/skeleton:onboard` —
   the run ends uncommitted with `git status` showing the installed files.
3. In a scratch repo with `CONTRIBUTING.md` and an `adr/` folder,
   `/skeleton:onboard` — it reports both before writing anything and
   offers the three choices; choosing the comparison writes
   `sdlc-adoption.md` and stops.
4. `bash plugin/scripts/onboard.test.sh` — the clash, merge and
   never-overwrite cases pass. In a scratch repo with its own `CLAUDE.md`
   and `.claude/settings.json`, `/skeleton:onboard` — `git diff` shows every
   original line of both still there.
5. In proof 2's repo, `git diff --cached CLAUDE.md` — commands, stack and
   architecture filled from the repo's own files, or `unknown — …`.
6. In proof 2's repo, `python3 .claude/skills/skeleton-update/update.py
   status` — up to date at the onboarded version.
7. Proof 2's final report — offers `/document-baseline` and the CI workflow,
   and `ls .github/workflows/claude-review.yml; echo "exit $?"` shows it
   absent unless taken.
8. `jq .skeleton_only .claude/skeleton.json` — lists `.claude-plugin/` and
   `plugin/`.

## Risks / rollback

- **Marketplace layout unverified until pushed.** Installing from GitHub
  can only be tried once the branch is pushed. If `/plugin install` from a
  branch isn't possible, proof 2 runs after the merge and tag, and a fix
  ships as a patch.
- Rollback: revert the merge. Nothing downstream depends on the plugin, and
  a marker without `declined` behaves as before.
