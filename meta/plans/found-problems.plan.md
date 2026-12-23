---
brief: meta/brief/found-problems.md
branch: meta-found-problems
date: 2026-12-23
---

# Problems found along the way become backlog briefs — Plan

## Affected files

- `.claude/skills/sdlc/streams.sh`, `streams.test.sh` — report a found file on
  the default branch as undecided.
- `.claude/hooks/session-start-check.sh`, `session-start-check.test.sh` — name
  it on the default branch.
- `.claude/autopilot/found.py` — new: reads the file, and records what the
  read-only agents report.
- `.claude/autopilot/run.py` — `Job.found`, the file's path.
- `.claude/autopilot/plan_gates.py`, `build_gates.py`, `docs_stage.py` — let
  that one file change.
- `.claude/autopilot/repo.py`, `sync.py` — committing as the branch's own
  committer moves from `sync.py` to `repo.py`, so `found.py` can use it.
- `.claude/autopilot/reports.py`, `plan_stage.py`, `verify_stage.py` — `found`
  in the reports of the plan check, the verifier and the reviewer.
- `.claude/autopilot/summary.py`, `finish.py` — the PR's section, and the line
  in what is left to do.
- `.claude/autopilot/tests/`: `fixture.sh`, `plan-stage.test.sh`,
  `build-stage.test.sh`, `verify-stage.test.sh`, `ship-stage.test.sh`.
- `.claude/skills/sdlc/SKILL.md`, `stages/1-brief.md`, `1-split.md`,
  `2-plan.md`, `3-build.md`, `4-ship.md` — the rule, and where it applies.
- `.claude/agents/`: `autopilot-plan.md`, `autopilot-plan-check.md`,
  `autopilot-build.md`, `autopilot-review.md`, `autopilot-docs.md`,
  `verifier.md`.
- `.claude/skills/autopilot/SKILL.md`, `.claude/autopilot/README.md`,
  `brief/README.md` — docs.
- At Ship: `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md`.

## Work order

1. **Undecided files in `streams.sh`.** For each `brief/found-<name>.md` on the
   default branch it prints
   `found-<name> <tab> undecided <tab> brief/found-<name>.md`. It reads the
   same ref as the rest, so `streams.sh HEAD` works too. The header comment
   says so.
   — test: `streams.test.sh`: a found file is listed as undecided; one only on
   a stream's branch is not; `found-001-x.md` is not taken for a stream
2. **The session start.** On the default branch, each undecided file gets a
   line, with: tell the user, and offer to decide which entries become briefs
   (the sdlc skill, "Problems found along the way").
   — test: `session-start-check.test.sh`: the file is named; without one the
   text isn't there
3. **The autopilot's agents may write the file.** `Job.found` is
   `brief/found-<slug>.md`. `stray_work`, `protected_changes` and the docs
   stage's "only docs changed" leave out that path and no other. The message
   of `stray_work` names it as allowed.
   — test: `plan-stage.test.sh`: a plan session that also commits the file goes
   on, and one that commits another file in `brief/` is still sent back;
   `build-stage.test.sh`: the same for a step's code; `ship-stage.test.sh`: the
   same for the docs agent
4. **The read-only agents report, the runner records.** The reports of
   `autopilot-plan-check`, `verifier` and `autopilot-review` get a list
   `found`. `found.py` adds each entry to the file as a bullet with the stage
   that found it, creates the file if needed, commits it alone as `Record what
   <stage> found` with the branch's own committer, and moves `job.start` to
   that commit, so a later clean-up keeps it. An empty list does nothing. It
   runs once a report counts, whatever the verdict: after `judgement`'s gates
   in the verify stage, and after the plan check's report. The prompts name the
   file, if it exists, and say to leave out what it already has, because each
   round of judging is a new session.
   — test: `verify-stage.test.sh`: the reviewer's entry is committed with its
   stage, by the branch's committer; the rework that follows an Important
   finding still passes its gates; the entry stays on the branch when the run
   stops; the next run can read the branch; the second reviewer's prompt names
   the file; nothing found makes no commit. `plan-stage.test.sh`: an entry of
   the plan check is recorded
5. **The PR and the ending.** `pr_body` gets a section "Found along the way,
   not caused by this change" with the file's entries, only if the file is
   there, and `unplanned` leaves the file out. `next_steps` gets a line under
   step 1, again only then: pick which become briefs by asking Claude in the
   worktree, or after the merge, when the session start names the file.
   — test: `ship-stage.test.sh`: the section, the line, and the file not
   listed as unplanned; without the file, neither the section nor the line
   (the exact ending it already checks)
6. **The rule and the stage files.**
   - `SKILL.md`, new "Problems found along the way":
     - What counts: a bug, a security hole or an inconsistency that would be
       there without this branch, and that this stream won't fix. Not wishes or
       style, and not one that already has a brief.
     - Where: `brief/found-<branch>.md`, a bullet per problem: file and line,
       what goes wrong and for which input, and the stage. Committed with the
       work at hand, never in a `Red:` commit. The heading and one example
       bullet are given there; no template file.
     - A security hole's entry names the file and says that it is one, not how
       to use it: the repo may be public. The user is told the rest directly.
     - Deciding: show the entries, the user picks. Each pick becomes a brief
       from `brief/TEMPLATE.md` with the next free number, holding what is
       known and leaving the rest thin. The file is deleted in the same commit,
       and `streams.sh HEAD` lists the new briefs. If the user doesn't want to
       decide now, the file stays and the session start names it after the
       merge. There, deciding happens on a `backlog-*` branch.
     - "Dropping a brief" adds: decide on its branch's found file first, since
       deleting the branch deletes that too.
   - `1-brief.md`, `1-split.md`, `2-plan.md`, `3-build.md`: one sentence each
     that says to record it, and where the rule is. A session reads only its
     own stage file.
   - `4-ship.md`: a new step 6, "Found problems", between Docs and Ship, which
     becomes 7. With no file and nothing found by this session or the
     verifier, there is nothing to do or ask. The light path runs it too. The
     intro's "don't stop between them to ask" names it as the exception. The
     PR body names the briefs written, as files not about this change.
   — test: none: instructions
7. **The agents' instructions and the docs.**
   - Plan and build agents: write the file as `SKILL.md` says; the build agent
     with a step's code. Its "What you may not change" names the exception.
   - Docs agent: a bug the docs reveal goes in the file, no longer only in the
     summary.
   - Plan check, verifier and reviewer: `found` in the report, never a reason
     for a FAIL or an Important finding. The verifier also lists them apart in
     an interactive session, and doesn't flag the file as unplanned.
   - The autopilot's skill (what to tell the user when a run ends) and README,
     and `brief/README.md`.
   — test: none: instructions

## Assumptions

- **The name is the branch's, not only a numbered slug.** A `docs-*` branch
  finds bugs too, and ships by the light path.
- **All three read-only agents report findings**, not only the reviewer. The
  brief says any stage, and what they see is lost otherwise.
- **A repeated entry is prevented by the prompt, not by the runner.** Two
  sessions word the same problem differently, so comparing text wouldn't
  catch it. A duplicate that slips through costs the user one line to read.
- **`REVIEW.md` doesn't change.** A project owns it, so a change would cost a
  hand merge. The CI review reads it, and may remark that the new briefs are
  outside the stream's scope. The PR body says why they are there.
- **The runner's record has no `Step:` line.** It holds only a file in
  `brief/`, which `build_commits` already leaves out.
- **The autopilot never writes the briefs**, even for an obvious finding. Which
  ones are worth a stream is the user's call.

## Tests

- New: none as files; the cases are named in steps 1 to 5.
- Updated: `streams.test.sh`, `session-start-check.test.sh`,
  `plan-stage.test.sh`, `build-stage.test.sh`, `verify-stage.test.sh`,
  `ship-stage.test.sh`. The fake reports in these and `fixture.sh` get
  `"found": []`, since the real schema requires it. That goes in step 4's red
  commit.
- Failure cases: a commit that git refuses stops the run with git's message,
  as every other git call of the runner does.
- Verification command: every `*.test.sh`, run in parallel. No output means
  all passed:

  ```bash
  git ls-files '*.test.sh' | xargs -P 4 -I{} sh -c 'bash {} >/dev/null 2>&1 || echo "FAILED: {}"'
  ```

  One that fails is run again alone before it counts as either.

## Docs

None in `meta/docs/`: the versioning scheme and the plugin don't change.

## Proof

By hand, in a scratch repo made with this branch's files:

1. On a stream's branch, commit a `brief/found-<slug>.md` with two entries as
   `SKILL.md` describes. The session-start hook still names the right stage,
   before and after the plan.
2. Read `4-ship.md`: step 6 asks, and comes before the push.
3. Write one entry as a brief, delete the file and run `streams.sh HEAD`: the
   brief is `not started` and `ready`, and nothing is undecided.
4. Read `4-ship.md` for a stream with no file: nothing is asked.
5. `ship-stage.test.sh` and `verify-stage.test.sh` cover this. No live run,
   since that costs money. So whether real agents fill in `found` sensibly
   stays unproven until the next real run.
6. Merge a branch that still has its file, and run the hook on the default
   branch: it names the file.

## Version

**3.5.0**, a minor: new capability that copies across cleanly. No file a
project owns changes. `streams.sh` prints a new kind of line, and its readers
in the skeleton pick lines by state or by slug, so they pass over it.
