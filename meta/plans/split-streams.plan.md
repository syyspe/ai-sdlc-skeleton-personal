---
brief: meta/brief/split-streams.md
branch: meta-split-streams
date: 2026-12-23
---

# One way to split work that is too big for one stream — Plan

## Affected files

- `.claude/skills/sdlc/streams.sh` — reads `needs:`, says what a stream waits
  for, and names a split document whose streams are all done.
- `.claude/skills/sdlc/streams.test.sh` — new. The script has only been tested
  through the hook so far.
- `.claude/hooks/session-start-check.sh`, `session-start-check.test.sh` —
  ready and waiting streams listed apart; a finished split named.
- `.claude/autopilot/preflight.py`, `tests/preflight.test.sh`,
  `tests/fixture.sh` — the gate on needs. The fixture gets `streams.sh`.
- `.claude/skills/sdlc/stages/1-split.md` — new: how to split.
- `brief/TEMPLATE.split.md` — new: the shared document.
- `brief/TEMPLATE.md` — `needs: []` in the frontmatter, explained under
  Related streams.
- `.claude/skills/sdlc/stages/1-brief.md`, `2-plan.md`, `4-ship.md`,
  `.claude/skills/sdlc/SKILL.md` — the rules around it.
- `.claude/skills/autopilot/SKILL.md`, `.claude/autopilot/README.md`,
  `.claude/skills/worktree/SKILL.md`, `.claude/skills/README.md`,
  `brief/README.md` — docs.
- At Ship: `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md`.

## Work order

1. **Needs in `streams.sh`.** A brief's frontmatter may have
   `needs: [061-run-ownership, 063-json-body-limit]`: whole slugs, on one line.
   A need is met when that stream is done. The output becomes:

   ```
   064-local-times <tab> not started <tab> ready
   066-api-404     <tab> not started <tab> waiting for 061-run-ownership, 063-json-body-limit
   065-forms       <tab> in progress <tab> Stage 2 (Plan) (065-forms) <tab> waiting for 062-save-conflicts
   ```

   The fourth column is there only when something is unmet. A stream in
   progress has its needs read from its own branch. A need that is no known
   stream shows as `099-typo (no such stream)`, and a `needs:` line that isn't
   a one-line list as `an unreadable needs line`, so neither is taken as met.
   An optional argument names the ref to read as the default branch:
   `streams.sh HEAD` checks a backlog branch before its PR.
   — test: `streams.test.sh`: no `needs`, an empty one, met, unmet, partly
   met, unknown, unreadable, in progress, `needs:` outside the frontmatter,
   and a ref as argument
2. **Finished splits in `streams.sh`.** For each `brief/split-<name>.md` on the
   default branch, reads the first column of the table under `## Streams`. If
   every row is a stream that is done, prints
   `split-<name> <tab> finished <tab> brief/split-<name>.md`. A `later` row, an
   open stream or a table without rows prints nothing.
   — test: `streams.test.sh`: all done, one open, a later row, no rows
3. **The session start.** "Not started" lists only the ready streams, and
   "Waiting for another stream" lists the others with what they wait for. Only
   a ready one makes it suggest starting a brief. A finished split adds a line
   saying which file to fold into the docs and delete. A backlog branch names
   `1-split.md` beside `1-brief.md`.
   — test: `session-start-check.test.sh`: ready and waiting apart, only
   waiting ones, a finished split
4. **The autopilot's preflight.** After "the brief is ready", the gate "the
   streams it needs are done" runs `streams.sh` and stops on the stream's
   `waiting for`. The script stays the only reader of `needs:`. The gate reads
   all of its output, not through `run_command`, which keeps only the end: with
   200 briefs that let a blocked stream through. A stream the script doesn't
   list stops the run too.
   — test: `preflight.test.sh`: unmet, with the brief on the default branch
   and on its own branch, stops and starts no agent; so does one among 200
   others; met goes on
5. **The split step and its template.**
   - `1-split.md`: when to split; how to cut (one plan and one PR per stream,
     blocking decisions first, streams that change the same files in sequence
     through `needs`, the old path working until a cut-over stream at the end);
     what to write (the shared document, one brief per stream that is clear
     enough, a `later` row for the rest); then `streams.sh HEAD` to check the
     needs, and Stage 4's light path. If nothing in it is ready, the needs go
     in a circle.
   - `TEMPLATE.split.md`: Goal, What the streams agree on, Streams (stream,
     needs, why there), Decisions. No state column.
   - `1-brief.md` sends work that needs more than one plan and PR there.
   — test: none: instructions
6. **The rules around it.**
   - `SKILL.md`: what `needs`, ready, waiting and finished mean; Stage 0
     offers the ready streams and names the waiting ones; dropping a brief
     also takes it out of other briefs' `needs` and the split's table; a
     finished split is folded into the docs on a `docs-<name>` branch.
   - `2-plan.md`: read the split document the brief links to; a stream that
     has to change what it says does so in its own PR; an unmet need means
     waiting or stacking.
   - `4-ship.md`: work found for the split becomes a brief or a `later` row in
     this PR. If every other row is done and there is no `later` row, this is
     the last stream: the docs step moves what is still true into `docs/` and
     deletes the split document.
   - The autopilot's skill and README, the worktree skill and
     `brief/README.md` say the same where they touch it.
   — test: none: instructions

## Assumptions

- **The shared document is `brief/split-<name>.md`, not in `docs/`**, where
  the seven existing ones are. `docs/` describes code that exists, and this
  describes work to come. In `docs/` it would need a content plan row, and a
  stream that edits it in Stage 2 would look as if its build had started:
  stage detection leaves out `brief/`, not `docs/`.
- **How the last stream is known** (the brief's open question): from the
  table, at Ship, after the sync with the default branch. Two streams open at
  once can each see the other as unfinished, so neither deletes the document.
  The finished line from step 2 catches that, on the next session on the
  default branch.
- **The autopilot never edits or deletes the document.** Its gates protect
  `brief/`, and that stays. If the last stream was built by the autopilot,
  the finished line catches that too.
- **Whole slugs in `needs`, not numbers.** They can be searched for and are
  what branches and plans are called. The brief didn't say which.
- **`needs` doesn't block interactive work.** A person may stack a stream on
  one that hasn't merged, as the worktree skill describes. The autopilot is
  refused, because its PR goes to the default branch.
- **The Needs column in the table is for the reader.** `needs:` in the brief
  is what counts, and `1-split.md` says so.
- **The root README doesn't change.** It leaves the stages to the sdlc skill,
  and downstream repos own it, so a change there would cost a hand merge.

## Tests

- New: `streams.test.sh` (steps 1 and 2)
- Updated: `session-start-check.test.sh` (step 3), `preflight.test.sh`
  (step 4)
- Verification command: every `*.test.sh`, run in parallel. No output means
  all passed:

  ```bash
  git ls-files '*.test.sh' | xargs -P 4 -I{} sh -c 'bash {} >/dev/null 2>&1 || echo "FAILED: {}"'
  ```

  Each suite works in temporary directories of its own. One that fails is run
  again alone before it counts as a failure, or as a pass.

## Docs

None in `meta/docs/`: the versioning scheme and the plugin don't change. Both
new files reach a downstream repo by the update skill and the onboard as they
are.

## Proof

By hand, in a scratch clone of job-app with this branch's `.claude/` files,
never in job-app itself:

1. Read `1-brief.md`: it says when to split, and names `1-split.md`.
2. Read `1-split.md` for the four rules on how to cut.
3. `bash .claude/skills/sdlc/streams.sh` with job-app's briefs as they are:
   nothing is reported as waiting.
4. Add `needs:` to 066 and 067, one with a typo: 066 is ready, since 061 and
   063 are done, and 067 names the stream that doesn't exist.
5. Run the session-start hook there: 066 is offered and 067 is listed as
   waiting.
6. `preflight.test.sh` covers this. No live run, since that costs money.
7. Write `brief/split-baseline-bugs.md` from the template with what
   `docs/baseline-bugs.md` says: everything has a place, without a state
   column.
8. Commit that on a `backlog-` branch and run `streams.sh HEAD`: the same
   states as in 4.
9. Read `4-ship.md` for the rule on work found for the split.
10. With plans for 066 and 067 added in the clone, `streams.sh HEAD` prints
    `split-baseline-bugs` as finished.

## Version

**3.4.0**, a minor: new capability that copies across cleanly. No file a
project owns changes. `needs` is optional. `streams.sh` adds a third column to
`not started` lines, and its readers in the skeleton change with it.
