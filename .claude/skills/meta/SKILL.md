---
name: meta
description: Use for work on the ai-sdlc-skeleton itself, not on a project made from it — changing its sdlc, skills, hooks, agents, autopilot, templates, bootstrap or README. The session start says when the repo is the skeleton; a meta-* branch is always meta work. Also user-invocable as /meta. Keeps the work's brief, plan and docs in meta/, never in brief/, plans/ or docs/, and ships each change with a version bump and a changelog entry that says how a downstream repo takes it.
---

# Meta work: changing the skeleton itself

The sdlc is the process the skeleton *ships*. Its `brief/`, `plans/` and
`docs/` reach every repo made from the template, so skeleton work never writes
there. Its artifacts go in `meta/` instead (`meta/README.md` has the layout).
`meta/` stays on the skeleton's default branch, and bootstrap deletes it from
new projects (`skeleton_only` in `.claude/skeleton.json`).

Don't run the `sdlc` skill or its stage files for this work. Read them as the
thing being changed.

## The branch

`meta-<name>` from `origin/HEAD`, with a short kebab-case name agreed with the
user and no number. The name is the slug of its artifacts:

- `meta/brief/<name>.md`
- `meta/plans/<name>.plan.md`

The default branch is PR-only, as everywhere: `default-branch-guard.sh` blocks
a direct push.

## The steps

Brief and plan may share a session, since meta work is done with the user in
it. Moving on is the user's call: say a step is done and ask before starting
the next. One rule does not bend: **nothing is built before its plan is
committed and the user has said to build it.**

1. **Brief.** Copy `brief/TEMPLATE.md` to `meta/brief/<name>.md`. In the
   frontmatter, set `slug: <name>` and add `branch: meta-<name>`. Write what
   the user said, asking one question at a time where it is unclear, as in
   `.claude/skills/sdlc/stages/1-brief.md`. Two questions apply to every
   meta brief:
   - What does it cost a repo made from the skeleton to take this change?
   - Does anything in it belong on the `skeleton_only` list?

   Commit it.
2. **Plan.** Copy `plans/TEMPLATE.plan.md` to `meta/plans/<name>.plan.md` and
   point `brief:` at the meta brief. Drop Contracts: the skeleton has no error
   or logging contract of its own. Proof entries are commands to run by hand,
   and the autopilot never runs them. Name the version bump the change will
   take, and why (`meta/docs/versioning.md`). Commit it, and wait for the user
   to approve it.
3. **Build.** Work through the plan's Work order step by step. A step that
   changes something executable (a hook, a script, the autopilot) goes red,
   green, refactor: its failing test is committed as `Red: ...` before the
   code. A step that only changes instructions or docs has no test.
   `simple-code` applies. If the build departs from the plan, update the plan
   in the same commit. Commit each step.
4. **Ship.** In order, without stopping between steps:
   1. `git fetch origin && git rebase origin/HEAD`.
   2. **Verify:** `for t in $(git ls-files '*.test.sh'); do bash "$t" >/dev/null || echo "FAILED: $t"; done`.
      No output means all passed. Give the real result.
   3. **`/review`**, and fix what it raises.
   4. **Version and changelog:**
      - Bump `version` in `.claude/skeleton.json`, and set the same version
        in `plugin/.claude-plugin/plugin.json` (`onboard.test.sh` fails
        until they match).
      - Add the entry at the top of `meta/CHANGELOG.md`, in the format in
        `meta/docs/versioning.md`.
      - Update any page in `meta/docs/` that the change makes untrue.
      - Commit.
   5. **PR:** `git push -u origin meta-<name> && gh pr create`. In the body,
      give the version, the verify result, and anything in the diff that the
      brief and plan didn't ask for. Say that the version gets tagged once it
      merges.
5. **Tag.** Once the user has merged the PR, tag the merge commit with the
   version. A tag is how a downstream repo finds "the skeleton at version X":
   ```
   git fetch origin
   git tag -a v<version> origin/HEAD -m "Skeleton <version>"
   git push origin v<version>
   ```
   `<version>` comes from `.claude/skeleton.json` on `origin/HEAD`. Pushing a
   tag publishes it, so ask the user first.

## Missing tags

At the start of any meta work, check that the default branch's version has
its tag. If it doesn't, an earlier merge was never tagged:
`git fetch --tags origin`, read `version` from `git show
origin/HEAD:.claude/skeleton.json`, then `git rev-parse -q --verify
v<version>`. If it's missing, find the merge commit that set that version and
offer to tag it (step 5) before starting.

## Trivial changes

For a typo, a wording fix, or a one-line fix with an obvious test: say it is
trivial, then branch, fix, and run Ship. Skip the brief and plan. The version
bump and changelog entry still happen, because a downstream repo needs to
know about the change either way.

## Adding a skeleton-only path

A file that only makes sense in the skeleton, never in a project made from it,
goes on `skeleton_only` in `.claude/skeleton.json`. The list has two readers:

- bootstrap deletes every path on it from a new project;
- the update skill (`.claude/skills/skeleton-update/`) skips them.

Prefer putting skeleton-only content under `meta/`. That path is already on
the list.

## Adding a project-owned path

A skeleton file that every project is expected to edit, as bootstrap edits
`CLAUDE.md`, goes on `project_owned` in `.claude/skeleton.json`. The update
skill merges a change to such a file into the project's copy instead of
asking about it. When bootstrap starts editing a file, add the file here in
the same change.

The update skill takes its list of changed files from git, between the two
versions' tags. Of a changelog entry's Updating notes, it acts on **Merge by
hand** and **Then**. So a merge note has to say what the change means,
because Claude resolves conflicts from it. A Then step has to be runnable as
written.
