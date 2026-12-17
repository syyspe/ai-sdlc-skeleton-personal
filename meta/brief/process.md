---
slug: process
branch: meta-process
date: 2026-12-17
---

# A process for working on the skeleton itself

## Problem

Work on the skeleton itself (its sdlc, skills, hooks, autopilot) has no
process of its own. Each time it has borrowed the sdlc's, and that fits badly:

- The sdlc stores its artifacts in `brief/` and `plans/`, and those ship to
  every repo made from the template. So skeleton work wrote a plan there and
  deleted it before the PR (e.g. `fa3315e`). Git history is the only record of
  the reasoning, and that work never had a brief or docs.
- The SessionStart hook can't tell the skeleton from a fresh template copy.
  The skeleton has no `.claude/.bootstrapped`, so every session in it is
  pushed into bootstrap and has to ignore that.
- A skeleton-update skill is coming next. It will let a downstream repo check
  for and apply skeleton updates. It needs a version number to compare and a
  record of what changed in each version, with notes on how to take it. Today
  neither exists. What the hand-syncs to job-app and gwt needed lives only in
  Claude's memory notes.

## What done looks like

1. A root `meta/` folder holds skeleton process work: `meta/brief/`,
   `meta/plans/` and `meta/docs/`, plus `meta/README.md` saying what goes
   where. It stays on the skeleton's default branch as its own record.
2. A `meta` skill (`.claude/skills/meta/SKILL.md`) says how skeleton work is
   done. A branch is named `meta-<name>`. Brief and plan go in `meta/`, and
   the plan is committed before any build. Ship runs every `*.test.sh` and
   `/review`, bumps the version, writes a changelog entry with update notes,
   and opens a PR. A trivial change can skip the brief, as in the sdlc.
3. `.claude/skeleton.json` records the skeleton's version, its source repo,
   and the paths that are skeleton-only (`meta/`, `.claude/skills/meta/`). It
   ships downstream: there it records which version a project came from.
4. `meta/CHANGELOG.md` has one entry per version. Each entry says what changed
   and what a downstream repo must do to take it. It starts with 1.0.0, the
   skeleton as of `b8125c0`, and continues with this change's own entry.
5. `meta/docs/versioning.md` describes the version scheme, the changelog
   entry format, the skeleton-only list, and how the skeleton recognises
   itself. A future update skill builds on that page.
6. Bootstrap deletes the skeleton-only paths from a new project, so `meta/`
   and the meta skill never reach one.
7. The SessionStart hook recognises the skeleton itself: its `origin` remote
   names the repo in `skeleton.json`'s `source`. There it points at the meta
   skill, never at bootstrap. On a `meta-*` branch it reports which of the
   brief and plan are committed. A template copy has a different remote and
   still gets bootstrap. `session-start-check.test.sh` covers all three
   cases.
8. A backlog brief for the update skill is written in
   `meta/brief/skeleton-update.md`.

## Approach

- **Versioning is semver, measured by what it costs a downstream repo.**
  Major: an update needs hand work in project-owned files (`CLAUDE.md`,
  `README.md`, `REVIEW.md`). Minor: a new capability that copies cleanly.
  Patch: a fix.
- **One list of skeleton-only paths, in `skeleton.json`.** Bootstrap reads it
  to delete those paths. The update skill will read it to skip them. The
  hand-syncs skip both paths already, since they copy `.claude/` and
  `.github/` but not root folders. The meta skill itself is on the list
  rather than kept elsewhere, because `.claude/skills/` is the only place
  Claude discovers project skills.
- **The changelog lives in `meta/`, not downstream.** A downstream repo reads
  it from upstream at update time, so its own tree never carries a stale
  copy.
- Templates: meta work copies `brief/TEMPLATE.md` and
  `plans/TEMPLATE.plan.md`. The meta skill says which plan sections don't
  apply (Contracts, Proof via the autopilot).
- Rejected: deleting meta artifacts before each PR, as before. The changelog
  has to stay on the default branch for the update skill, and once it does,
  briefs and plans can stay beside it.
- Rejected: keeping the meta skill in `~/.claude/skills`. It wouldn't be
  versioned with the skeleton, and it would show in every project.

## Out of scope

- The update skill itself. It gets only a backlog brief here.
- Working out the version of existing downstream repos (job-app, gwt,
  factory-trial). That belongs to the update skill's brief.
- Porting any of this to the team skeleton (`../ai-sdlc-skeleton`).
- Moving past skeleton plans from git history into `meta/`.

## Open questions

- Should the meta process keep the sdlc's one-stage-per-session rule? The
  default is no: skeleton work is done interactively, and brief and plan
  often fit in one session. Building still waits for a committed plan.
