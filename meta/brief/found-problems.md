---
slug: found-problems
branch: meta-found-problems
date: 2026-12-23
---

# Problems found along the way become backlog briefs

## Problem

A stage often finds a bug or an inconsistency that its stream didn't cause.
The session mentions it, along the lines of "found X, but it was pre-existing
and worth a stream of its own later", and the user easily forgets it.

Nothing in the sdlc says what to do with such a finding. Each stage is also
its own session, so one made in Plan or Build is gone by Ship unless it was
written down.

## What done looks like

1. Any stage that finds a problem its stream didn't cause, and won't fix,
   records it in `brief/found-<slug>.md`, where the later stages see it.
2. The last step before the PR shows the user what was found and asks which of
   it should become backlog briefs.
3. The ones the user picks are written as briefs in the stream's own PR, and
   show as not started once merged. The others are dropped knowingly. Either
   way the file is deleted.
4. A stream that found nothing has no such file, and asks nothing.
5. The autopilot, which has nobody to ask, records its findings in the same
   file and lists them in its PR. The user decides on the PR's branch, or
   after the merge.
6. A file that reached the default branch undecided is named at the session
   start, until someone decides.

## Approach

One file per stream, not one shared list: parallel streams would all add to
the end of a shared file and conflict at merge, and somebody would have to
tidy it. With a file per stream, the file being there means "not decided yet".
No state is kept by hand. `streams.sh` reports it, as it does a finished split.

Rejected:

- A section of the plan: Stage 1 has no plan yet, and a merged plan would keep
  the entries with nothing to say whether they were decided.
- Commit messages: easy to miss and hard to correct.
- A backlog PR for every Ship that found something: a second branch and PR
  each time, for a few files.

The autopilot's plan and build agents may change nothing in `brief/` today.
This one file becomes an exception. Its read-only agents return what they
found in their reports, and the runner records it.

## Cost for a repo made from the skeleton

The changed files copy across, with nothing to merge by hand. Nothing goes on
`skeleton_only`.

## Out of scope

- Fixing the found problems in the stream that found them.
- Looking for problems: this only keeps the ones a stage comes across.

## Related streams

- `split-streams`, merged as 3.4.0: it added the rule for work a split finds
  for itself, which stays as it is, and the pattern this one follows.

## Open questions

None. Settled with the user on 2026-12-23: a file per stream, the briefs in
the stream's own PR, and the same file for the autopilot.
