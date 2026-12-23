---
slug: split-streams
branch: meta-split-streams
date: 2026-12-23
---

# One way to split work that is too big for one stream

## Problem

A feature or other piece of work is sometimes too big for one stream. It has
been split many times, by cutting it into stream-size chunks and writing a
document with a table of the streams and their dependencies. Nothing in the
sdlc says how, so each split has done it a little differently. There are seven
such documents, four in job-app and three in django-m:

- **State is kept by hand** in six of the seven tables, against the sdlc's
  rule that state is read off git. job-app needed a PR of its own (#104) to
  mark 061 done, and django-m's parity document has to say that its table
  isn't the source of truth.
- **Dependencies are only in prose.** `streams.sh` doesn't know them, and
  `/sdlc` offers unstarted briefs lowest number first, blocked or not.
- **The rules for picking the next stream** are in one feature's document,
  `job-search-agent.md`, and two later ones link to it.
- **Briefs are written at different times**: all up front in some splits,
  only named or outlined in others.
- **Numbering was worked around.** `035a` kept the build order, but
  `streams.sh` doesn't match that form and never lists it.

## What done looks like

1. Stage 1 says when a brief is too big for one stream, and sends the session
   to a split step in a file of its own, read only then.
2. The split step says how to cut the work: one plan and one PR per stream,
   decisions that block others first, streams that change the same files in
   sequence, and the old path working until a last cut-over stream.
3. A brief can name the streams it needs in its frontmatter (`needs:`). A
   brief without it works as before.
4. `streams.sh` reports an unstarted stream as ready, or as waiting and for
   which streams. A `needs` that names no known stream is reported, not
   ignored.
5. `/sdlc` and the session start offer only the ready streams, and name the
   waiting ones.
6. The autopilot's preflight refuses a stream whose needs aren't done.
7. There is a template for the shared document: the overall goal, what the
   streams agree on, the streams with their needs and the reasons for the
   order, and the decisions made. It has no state column.
8. The shared document and the briefs ship together in one `backlog-<name>`
   PR. A stream too vague to brief stays in the document as a "later" row.
9. A stream that finds more work for the split adds a brief with its `needs`,
   or a "later" row, in its own PR.
10. The last stream of a split moves what is still true in the shared document
    into the regular docs, and deletes it in its own PR.

## Approach

- **Part of the `sdlc` skill, not a new skill.** The need shows up in the
  middle of Stage 1, and picking the next stream is already `/sdlc`'s job. A
  second skill would divide those rules between two places.
- **`needs` in the brief, state from git.** Rejected: a state column kept up
  to date by each stream, which is what the documents do now. It costs
  commits and falls behind.
- **Order comes from `needs`**, so numbers only have to be unique and
  suffixes like `035a` aren't needed.
- **The shared document is temporary.** Rejected: keeping it as the feature's
  design record. job-app's `job-search-agent.md` is 842 lines, and every later
  change has to update it as well as the subsystem docs.

**Downstream cost:** expected to be copying the changed files, and a minor
version. `needs` is optional, so existing briefs stay valid. Existing split
documents can stay as they are. Nothing here goes on `skeleton_only`.

## Out of scope

- Converting the documents job-app and django-m already have.
- Starting several streams at once, or having the autopilot work through a
  split by itself.
- Problems a stream finds that it didn't cause: `found-problems`, next.

## Open questions

- How a stream knows it is the last one, when two can be open at once and
  "later" rows may remain. The plan decides.
