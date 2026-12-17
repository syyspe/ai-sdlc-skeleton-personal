---
slug: brownfield-onboard
branch: meta-brownfield-onboard
date: 2026-12-17
---

# A plugin that onboards an existing repo onto the skeleton

## Problem

The skeleton only reaches new projects: you template a repo from it and
bootstrap asks you about a project that doesn't exist yet. A repo that already
has code, history and maybe a process of its own has no way in. Bootstrap
assumes an empty repo, and copying the files by hand means clashing with the
project's `CLAUDE.md`, `.claude/` and folders, then filling in by guesswork
what the code could have said.

No particular repo is waiting for this, so the onboarding is meant to be as
generic as possible, not shaped by one codebase.

A plugin is how it reaches an existing repo: install it, run one command.
The process itself stays as files in the repo, as in every project made from
the skeleton. Moving the process into the plugin was considered and set aside
(Out of scope).

## What done looks like

1. This repo is its own plugin marketplace: a `.claude-plugin/marketplace.json`
   and the plugin under `plugin/`. The plugin installs from this repo at a
   version tag, and what it installs is the skeleton at that same version, so
   the two can never drift apart.
2. The plugin has an onboard command that works in an existing repo. It
   leaves everything uncommitted for the user to review and put on a branch.
3. **Detect an existing process first, before writing anything.** Signs
   include: `CONTRIBUTING.md`, PR or issue templates, `CODEOWNERS`, ADR, RFC
   or design-doc folders, `CLAUDE.md`, `AGENTS.md`, `.cursor/rules` or Copilot
   instructions that describe a workflow, CI that enforces branch names, PR
   labels or release steps, and `brief/` or `plans/` folders that mean
   something else. When it finds any, it reports them with their paths and the
   user decides whether to go on with the sdlc. It offers to:
   - write a comparison, `sdlc-adoption.md` at the repo root, uncommitted, of
     what the sdlc would change, add and retire, for the team to read before
     deciding;
   - stop, so the user can make their own comparison by any means they like
     (another AI assistant, reading it themselves); this writes nothing;
   - go on without one.
4. **Never overwrite silently.** When the repo already has what the skeleton
   would install:
   - `CLAUDE.md` is merged: the skeleton's sections give the structure, and
     every line the project had is kept, in the matching section or one of
     its own. No project instruction is dropped.
   - `.claude/settings.json` is merged as JSON: the skeleton's hooks are added
     beside the project's hooks and permissions, and nothing of the project's
     is removed.
   - Any other clash (a file, a skill or agent of the same name, a folder that
     means something else) is put to the user: keep the project's, take the
     skeleton's, or rename one. A file the project keeps goes on
     `project_owned`, so `/skeleton-update` merges into it later.
5. **Fill from the code.** It fills what bootstrap would ask about from what it
   reads in the repo, and asks only for what it can't find:
   - `CLAUDE.md`: commands, stack, architecture, and `Errors:` and `Logging:`
     where the code already follows a pattern;
   - the three project hooks: protected paths, the formatter, the deploy
     command;
   - the autopilot's `config.json`;
   - the paths `REVIEW.md` excludes.

   No scaffolding step: the code exists.
6. It writes `.claude/skeleton.json` with the version installed, so
   `/skeleton-update` works on the repo from then on.
7. At the end it offers, and doesn't run:
   - `/document-baseline`, which is slow and documenting a large codebase is
     its own decision;
   - `.github/workflows/claude-review.yml`, which runs in CI, needs an API key
     secret and so changes things for the whole team.
8. `plugin/` and `.claude-plugin/` are on `skeleton_only`.

## Approach

The plugin is an installer, not a runtime. After the onboard, the repo is in
the same state as a project made from the skeleton and bootstrapped: its own
copy of `.claude/`, `brief/`, `plans/`, `REVIEW.md` and `CLAUDE.md`, and a
marker that `/skeleton-update` reads.

**Cost to a repo made from the skeleton:** nothing. The new paths are
skeleton-only, so bootstrap deletes them and `/skeleton-update` skips them.
The one thing that could reach downstream repos: if bootstrap and onboard come
to share their placeholder-filling instructions, the shared file ships to
projects too. The plan decides whether they share it.

Rejected:

- Moving the process into the plugin (skills, agents, hooks, autopilot running
  from `${CLAUDE_PLUGIN_ROOT}`, the repo keeping only project state). About 45
  files name `.claude/` paths, the autopilot starts its agents by name, every
  downstream repo would have to migrate, and the hooks would stop being
  guardrails: a plugin runs only for those who install it, and anyone can turn
  it off.
- A plugin in a separate repo that pins a skeleton commit. It has to be bumped
  on every skeleton release, and it drifts when it isn't.

## Out of scope

- The process as a plugin (Approach, Rejected).
- The gwt-migration-kit and its own onboard skill. Its `install-sdlc-base.sh`
  was prior art for this brief; nothing about it is to be considered.
- A repo made from the skeleton, or one already onboarded: the onboard stops
  and points to `/skeleton-update`.
- Running `/document-baseline` or adding the CI workflow without being asked.
- Committing, branching or opening a PR in the target repo.

## Open questions

- Whether bootstrap and onboard share their placeholder-filling steps, and
  where a shared file would live.
- How the onboard gets the skeleton's files at its version: from the plugin's
  own install of this repo, or by fetching the tag.
- How the plugin is tested, given the onboard is mostly instructions.
