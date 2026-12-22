---
slug: autopilot-brief
branch: meta-autopilot-brief
date: 2026-12-22
---

# A brief written for the autopilot, and the run started from it

## Problem

Getting work to the autopilot takes two passes over the same brief. First the
regular Stage 1 writes and commits it, then `/autopilot <slug>` checks whether
it can be built with nobody to ask, and often sends the user back into it.
Most of what that check looks for could be settled while the brief is being
written: items that can't be checked, open decisions, too large a scope,
overlapping streams. `/autopilot` can't be the starting point, since it
refuses to write a brief.

Starting the run is a further step by hand. The brief's branch is checked out
in the main checkout, so the user switches away from it, then pastes a command
into another terminal. If the run stops, they go back to a session and run
`/autopilot` again to find out why.

The user wants to start a brief as one meant for the autopilot, have it ready
in one go, and start the run directly after.

## What done looks like

1. `/autopilot` with no brief to check, or with a description of the work
   (`/autopilot add csv export`), starts a new brief: it takes the next
   number, agrees the slug, and creates the branch. `/autopilot <slug>` for an
   existing brief checks it, as now.
2. The interview asks Stage 1's questions and applies the readiness criteria
   as it goes. When the brief is committed, it needs no second check.
3. Every open question in the committed brief is either answered or
   explicitly left to the planner.
4. Work that doesn't suit the autopilot (its result has to be looked at, or it
   changes files the autopilot may not) is pointed out as soon as it shows,
   and the regular process is offered instead.
5. The project checks (Test command, `setup`, `cleanup`, the sandbox choice)
   happen in the same session, before the run is offered.
6. The session ends the brief by committing it, putting the main checkout back
   on the default branch, and asking whether to start the run now. It says
   what the run may cost at most. It never starts one without a yes.
7. On yes, `run.py` runs as a background task of the session, where the user
   can see that it is running and open its output.
8. During the run, the session gives a short update when a stage changes and
   when a gate fails, and on nothing else. It doesn't touch the stream's
   worktree or branch meanwhile.
9. When the run ends with a PR, the session gives its address, the
   assumptions to read first, and the next steps.
10. When the run stops, the session reads the logs, says why, settles the
    question with the user, commits the answer to the brief or plan, and asks
    before starting again.
11. On no, the session gives the command to run in a terminal, as now.
12. Stopping the background task stops the run as cleanly as Ctrl-C does: the
    agent and its child processes end, and `run.md` is written.
13. The regular `/sdlc` brief works as before, and its handoff doesn't
    advertise the autopilot.
14. The root README, the autopilot's README and the `sdlc` skill describe the
    new way in.

## Approach

- **`/autopilot` is the way in**, not a flag on `/sdlc` or a field in the
  brief. The user picks the autopilot by the command they type, and the brief
  stays an ordinary one: either process can take it over at any commit.
- **One source for the interview.** The skill points to
  `.claude/skills/sdlc/stages/1-brief.md` for the questions and adds only its
  own criteria, so the two can't drift apart.
- **The run is a background task**, and the updates come from watching its
  output. The run mustn't depend on the watcher, which has a time limit of its
  own and has to be renewed on a long run.
- **The session reports during the run and acts only after it.** The runner
  already handles failed gates and rework. A session editing the same worktree
  would get in its way, and each update costs a turn.

Rejected: always running in a separate terminal. It keeps live progress and
Ctrl-C, but a stopped run then needs a new session to explain it. It stays as
the answer to "no".

**Downstream cost:** copying the changed files. `README.md` is a merge by
hand, optional. A minor version, 3.3.0.

**`skeleton_only`:** nothing.

## Out of scope

- Changing the stages, gates or limits of a run.
- Following up on the PR after the run.
- Keeping a run alive after its session is closed. The same command continues
  from the last commit that passed.
- Starting runs for several briefs at once, or from a backlog.

## Open questions

- Does `run.py` work when started from inside a session? It starts `claude`
  sessions of its own, which inherit the outer session's environment. The plan
  tries it.
- What does stopping a background task send, and what does `run.py` do then?
  It handles Ctrl-C, and no handling of a terminate signal was seen in it. The
  plan tests it.
- Does a background task have a time limit shorter than a long run?
- Which output lines mark a stage change and a failed gate, and can they be
  matched reliably? The plan decides whether `run.py` needs to print a clearer
  line.
- Does the session's permission mode let it start the run after the user's
  yes, or does the project need a permission rule for it?
