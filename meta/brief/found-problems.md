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
   records it where the later stages see it.
2. The last step before the PR collects the findings and asks the user which
   of them should become backlog briefs.
3. The ones the user picks are written as briefs, and show as not started
   once merged. The others are dropped knowingly.
4. A stream with no findings asks nothing.
5. The autopilot, which has nobody to ask, lists the findings in its PR.

## Out of scope

- Fixing the found problems in the stream that found them.
- Looking for problems: this only keeps the ones a stage comes across.

## Related streams

- `split-streams`, first: it adds `needs:` to briefs and the rule for work a
  split finds for itself. Both change the sdlc's stage files.

## Open questions

- Where a finding is recorded between sessions: a section of the plan, or
  commit messages. A Plan session's findings need a place too.
- Whether the new briefs go in the stream's own PR or in a backlog PR.
  `streams.sh` reads a brief on the default branch, so either works.
- What the autopilot's user does to turn a listed finding into a brief.
