---
brief: meta/brief/skeleton-update.md
branch: meta-skeleton-update
date: 2026-12-17
---

# A skill that updates a project from the skeleton — Plan

## Affected files

- `.claude/skills/skeleton-update/update.py` — new: the deterministic part.
  Subcommands `status`, `plan`, `apply`, `check` and `finish`. Built as
  three modules: `update.py` (the commands), `skeleton.py` (git, the marker,
  the tags) and `classify.py` (the classes, and `check`'s differences).
- `.claude/skills/skeleton-update/update.test.sh` — new: builds a throwaway
  skeleton with tagged versions and a project made from it, and runs each
  subcommand against them.
- `.claude/skills/skeleton-update/SKILL.md` — new: the flow around the
  script: asking, the changelog's hand-merge and Then notes, the branch and
  the PR. `/skeleton-update`.
- `.claude/skeleton.json` — gains `project_owned`.
- `.claude/skills/bootstrap/SKILL.md` — a file bootstrap edits that isn't
  already on `project_owned` gets added to it.
- `.claude/skills/README.md`, `README.md` — the new skill in the skills
  paragraph and the layout table.
- `.claude/skills/meta/SKILL.md` — the changelog's Updating notes now have a
  reader that acts on them; say what that reader needs.
- `meta/docs/versioning.md` — `project_owned`, and how an update reads the
  skeleton.

## How it works

The skill never works from a list of files in the changelog. Which files
changed between two versions comes from git, on the skeleton's tags:

1. `git fetch <source> '+refs/tags/v*:refs/skeleton/v*'`. The skeleton's
   tags go in a namespace of their own, so they can't collide with the
   project's own `v*` tags. `<source>` comes from the local
   `.claude/skeleton.json`.
2. `git diff --no-renames --name-status refs/skeleton/v<local>
   refs/skeleton/v<target>` lists each changed path. A rename counts as a
   delete plus an add.
3. Each path is put in one class, tested in this order:

| Class | When | `apply` does |
|---|---|---|
| skip | under a `skeleton_only` path (local or target list), or `.claude/skeleton.json` | nothing |
| merge | under a `project_owned` path | `git merge-file` of local, `v<local>`, `v<target>`. A clean result is written and listed for review. A conflict is left as an ask |
| copy | changed or added upstream, and the local file is what `v<local>` shipped, or is missing | `git checkout refs/skeleton/v<target> -- <path>` (keeps the file mode) |
| delete | deleted upstream, and the local file is what `v<local>` shipped | `git rm` — unless a tracked file outside the deleted paths still names the path, which makes it an ask |
| ask | anything else: the project changed a file the skeleton changes or deletes, or added its own file at a path the skeleton adds | nothing |

Plus one ask that isn't a changed path: a project file under a folder the
skeleton removes entirely, which would be left behind.

The Updating notes in `meta/CHANGELOG.md` (read from
`refs/skeleton/v<target>`) are still read, in version order. They're for
the people and Claude doing the hand work: what a merge means, and the
Then steps.

**How it knows the update is done (brief, open question 2).** `check
<version>` compares every path in the skeleton at `v<version>`, minus
`skeleton_only` and `project_owned`, with the working tree. It lists each
one that differs or is missing. `finish <target>` runs `check <target>` and
writes the marker only when nothing is listed. So every local difference
that is kept has to be claimed on `project_owned` first. Then the marker is
true by construction, and the next update doesn't ask about it again
(brief, open question 4).

**The marker after `finish`:** `version` becomes the target version.
`skeleton_only` becomes the target's list. `project_owned` becomes the local
list plus anything new on the target's list. `source` stays as it is.

## Work order

1. `update.py status`: reads the local marker, fetches the tags, and prints
   the local version, the newest tag, and the changelog entries in between.
   It stops with a message, and changes nothing, when the repo is the
   skeleton itself (`origin` is `source`), when there is no
   `.claude/skeleton.json`, or when the local version has no tag. — test:
   `update.test.sh` cases: behind by two versions, lists both entries newest
   first; up to date; no marker; run in the skeleton; a project tag `v9.0.0`
   of its own doesn't count as a skeleton version.
2. `update.py plan <target>`: prints each changed path with its class and
   reason, as in the table above. — test: one fixture case for each class:
   clean copy, add, local edit (ask), pristine delete, a delete still
   referenced elsewhere (ask), a delete the project edited (ask), an add
   where the project has its own file (ask), `project_owned` (merge), a
   skeleton-only path (skip), a folder removed with a project file left in
   it (ask).
3. `update.py apply <target>`: does what `plan` printed, stages it, and
   prints what's left to ask about. A `project_owned` file merges with
   `git merge-file`, and a conflict is left as it was and listed. It refuses
   with uncommitted changes. — test: after `apply` in the fixture, each
   class's file is as the table says, and the asks are listed; a dirty tree
   is refused.
4. `update.py check <version>` and `finish <target>`. — test: `check`
   lists an edited unclaimed file and passes over a claimed one; `finish`
   refuses while `check` lists something and writes the marker (version,
   lists) once it doesn't.
5. `SKILL.md`. The flow:
   1. Run `status`. When the repo is behind, the user chooses whether to
      update.
   2. If `project_owned` is missing (any repo from before this version),
      run `check <local>` first. Show each file that differs, and ask which
      differences are deliberate. Start `project_owned` from the target's
      list plus those. A difference that isn't deliberate is put back to
      what the skeleton shipped, after asking.
   3. On branch `skeleton-update-<target>` from the default branch, run
      `plan`, then `apply`.
   4. Take each ask to the user, one at a time: keep the project's file
      (and claim it), take the skeleton's, or merge them (and claim it).
   5. Go through each version's Updating notes in order, for Merge by hand
      and Then.
   6. Run `finish`, commit, and open one PR. Its body lists every merge
      and every ask, with what was done about each.

   — test: none, instructions only.

   Built with the branch step before the claims step, since the claims are
   committed on the update branch.
6. `project_owned` in `.claude/skeleton.json`, holding what bootstrap
   edits: `CLAUDE.md`, `README.md`, `REVIEW.md`, `.gitignore`,
   `.claude/autopilot/config.json`, `.claude/hooks/production-gate.sh`,
   `.claude/hooks/post-edit-reminder.sh` and
   `.claude/hooks/protected-paths.sh`. Also bootstrap's note, the two skill
   listings, the meta skill and `versioning.md`. — test: none, a data list
   and docs. (`update.test.sh` builds its own markers.)

## Assumptions

- **One diff across the whole span, not one pass per version.** Applying
  each version's file changes in turn ends in the same files, at the cost of
  a pass per version. The notes are still read in version order. This
  departs from brief item 2's "applies those versions in order".
- **The changelog stays prose** (brief, open question 1). Git supplies the
  file lists, so the notes only have to explain the hand work, which a
  machine-readable form couldn't do anyway.
- **The session start doesn't check for updates** (brief, open question 3).
  It would fetch from the network at every session start, for something
  that changes a few times a month. `/skeleton-update` checks on demand.
- **`project_owned` is in the marker**, beside `skeleton_only`, and it
  ships. Over-listing is safe. A file on the list that is still pristine
  merges to exactly the skeleton's version, so it costs one line in the
  PR, not a question.
- **Python**, like `doc-check.py` and the autopilot, with a bash test like
  the rest. It uses only the standard library and git.
- **Not on `skeleton_only`** (brief, open question 6): the skill is the
  part a project runs. Running it in the skeleton stops at step 1.
- **2.0.0** (brief, open question 5). A repo from before this version has
  to copy the skill folder by hand to get it at all. Its README row is a
  merge into a project-owned file. Its first run asks the user to claim its
  local differences. Under `versioning.md`, hand work in a project-owned
  file is major.

## Tests

- New: `.claude/skills/skeleton-update/update.test.sh`, the cases in steps
  1–4.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done`

## Docs

- Update: `meta/docs/versioning.md` — `project_owned` in the marker, the
  tag namespace an update fetches into, and the fact that file lists come
  from git, not the notes.
- Update: `README.md` layout table, `.claude/skills/README.md`.
- No `docs/`: the skeleton has none of its own.

## Proof

Run by hand from the skeleton checkout, against a throwaway worktree of
django-m (`git -C /projects/django-m worktree add
/tmp/claude-1000/s/253566266955/scratchpad/dm origin/HEAD`). django-m is at
1.1.0, and 1.1.1 is tagged.

1. `cd …/dm && python3
   /projects/ai-sdlc-skeleton-personal/.claude/skills/skeleton-update/update.py
   status` — 1.1.0 → 1.1.1, with the 1.1.1 entry.
2. Same, `plan 1.1.1`, then `apply 1.1.1` and `git status --short` —
   `.claude/autopilot/tests/fixture.sh` and `tests/config.json` copied.
   django-m's own `autopilot/config.json` is untouched, and nothing is left
   to ask.
3. Same, `check 1.1.0` — lists the deliberate differences in django-m
   PR #39's table, which is what a first run would ask about.
4. `bash .claude/skills/skeleton-update/update.test.sh`

Then remove the worktree.

## Risks / rollback

- `apply` writes to the working tree of a project. It only runs on a clean
  tree, on the update branch, so `git checkout .` and deleting the branch
  undo it.
