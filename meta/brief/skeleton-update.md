---
slug: skeleton-update
branch: meta-skeleton-update
date: 2026-12-17
---

# A skill that updates a project from the skeleton

## Problem

Skeleton changes reach the repos made from it only by hand. Someone has to
diff each repo against the skeleton commit it forked from, copy what copies,
and hand-merge the files bootstrap edited. The knowledge of how to do that
for job-app and gwt lives in Claude's memory notes, not in either repo. Those
repos have fallen behind (job-app is missing more than half a dozen skeleton
PRs as of 2026-12-11) because each sync is a session of archaeology.

Since 1.1.0 the skeleton has what an update needs to start from:

- a version in `.claude/skeleton.json`, which ships downstream;
- `meta/CHANGELOG.md`, with update notes for each version.

## What done looks like

1. A skill, shipped to projects, that says whether a newer skeleton version
   exists. It compares the local `.claude/skeleton.json` `version` with the
   one at its `source`, and lists the changelog entries in between.
2. If the user chooses to update, it applies those versions in order, on a
   branch, and opens a PR:
   - copies what each entry says copies;
   - merges by hand what it says needs merging;
   - deletes what it says to delete;
   - skips `skeleton_only`;
   - bumps the local version.
3. It handles a repo made before 1.1.0, which has no marker, by working out
   its fork point.

## Approach

Not decided. Starting points:

- Read upstream without cloning into the project:
  `git fetch <source> <default-branch>`, then `git show FETCH_HEAD:<path>`.
  The changelog is read from upstream, never from a local copy.
- Finding the fork point: the method in the job-app memory notes. Files
  bootstrap never edits match some skeleton commit byte for byte, so walk
  back through skeleton commits with `cmp` until they match.
- One PR per update run, however many versions it spans.

## Out of scope

- Pushing changes from a project back to the skeleton.
- The team skeleton (`../ai-sdlc-skeleton`), which has no marker.

## Open questions

- Do the changelog's update notes need a machine-readable form, or can the
  skill work from the prose?
- How does the skill check that the copied files really match the version it
  claims to have reached?
- Should the session start mention when a project is behind? That would cost
  a network fetch at every session start.
- Fork point for repos made before 1.1.0: walk back to an exact skeleton
  commit, or settle for the nearest tagged version?
