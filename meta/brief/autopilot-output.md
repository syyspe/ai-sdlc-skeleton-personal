---
slug: autopilot-output
branch: meta-autopilot-output
date: 2026-12-18
---

# The autopilot says where it is, and what to do when it's done

## Problem

The user ran the autopilot on a real project, django-m (026-shortlist-443,
PR #43, 25 minutes). It worked well, but the terminal left two gaps:

- **The finish line gives no next steps.** It prints the PR's address and
  "It is a draft. Read it as you would anyone's: no person has yet." It
  doesn't mention the proof page, trying the change, merging, or cleaning up.
  After the merge, django-m still had the stream's worktree and branch.
- **The build doesn't say what it's on or how far it is.** A line reads
  `build: autopilot-build is working (step 6 green)`: no word on what step 6
  is, or that there are 8.

Why now: the autopilot is in use on a real project, and these are the first
things its user missed.

## What done looks like

1. A run that opens its PR ends with numbered next steps, with the stream's
   real paths, branch and address filled in:

   ```
   The PR is open, as a draft: https://github.com/syyspe/django-m/pull/43
   No person has read this code yet. What's left is yours:

   1. Read the PR, its Assumptions first, and the proof page:
      /projects/django-m/.autopilot/proof/026-shortlist-443.html
   2. Try it. The branch is checked out here, with its dependencies installed:
      cd /projects/django-m-026-shortlist-443
      Build and run it as CLAUDE.md says. Commit and push any fixes from here.
   3. Mark the PR ready and merge it, on GitHub.
   4. Then update your checkout and clean up:
      cd /projects/django-m
      git switch master && git pull
      git worktree remove /projects/django-m-026-shortlist-443
      git branch -d 026-shortlist-443
   ```

2. The proof page is left out when the run made none, and "with its
   dependencies installed" when the project has no `setup`.
3. The same steps are in the run's `run.md`, for after the terminal closes.
4. Each line that starts a turn of the build says what the step is, its
   number, how many there are, and whether it's the test or the code:

   ```
   build: The cap (step 6/8, test)
   build: The cap (step 6/8, code)
   build: Mark stream 3 done (step 8/8)
   ```

   A step without a test has only the number. A run that continues at step 6
   says 6/8.
5. The description comes from the plan's Work order, and works on plans that
   are already written. A long one is cut at about 70 characters.
6. The plan template asks for a short phrase at the start of each step.
7. The root README, the autopilot's README and the `/autopilot` skill
   describe the new ending.

## Approach

- **Finish:** the runner knows every value already: the worktree, the main
  checkout, the default branch, the proof page and whether there is a `setup`.
- **Trying it happens in the worktree**, not by switching branches in the
  main checkout: git refuses to check out a branch that a worktree has, and
  the worktree has the dependencies already.
- **Description:** the step's text up to its first colon, full stop, dash or
  line of bullets, without Markdown's bold. That gives "Add and remove", "The
  compare page" and "The cap" for django-m's 026 plan.

Rejected: removing the worktree for the user. The run ends before the merge,
and the user may want to fix something in it first.

Rejected: asking the build agent for a description. It costs tokens, and the
plan has one.

**Downstream cost:** copying the changed files. `README.md` and, where a
project changed it, `plans/TEMPLATE.plan.md` are merges by hand, both
optional. A minor version, 3.2.0.

**`skeleton_only`:** nothing.

## Out of scope

- The ending of a run that stopped. It says why already.
- The other stages' lines, such as `plan: autopilot-plan is working`: they
  have no steps to count.
- The gate lines between the turns, such as `build step 6 green: ok: lint
  passes`.
- Running the project for the user, or finding out how. `CLAUDE.md` says it.

## Open questions

- Do the cleanup commands work as printed in the usual cases? `git worktree
  remove` with ignored files there (`node_modules`, `.venv`, a copied
  `.env`), and `git branch -d` after a squash merge, or once GitHub has
  deleted the branch. The plan tries them.
- Does a project that runs in Docker, as django-m does, leave containers or
  volumes behind that are named after the worktree? If so, should the
  ending say anything about it? The plan looks.
- Do logs or tests depend on the words `red` and `green` in the step's name?
  The gate lines and `turns.jsonl` use it. The plan decides whether only the
  terminal's line changes.
