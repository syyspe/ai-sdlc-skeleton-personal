# AI-Native SDLC Skeleton (personal scale)

A starter repo for running your own projects with Claude embedded at every
stage. Adapted from the [AI-Native SDLC
Playbook](https://claude.com/blog/the-ai-native-sdlc-playbook), with the
organizational scaffolding taken out: no product owners, no policy owners, no
sign-off chain, no SLO control bands, no on-call routing. One person, working
on their own things, with an agent that has enough structure to stay honest.

The core idea survives the shrink: **every stage produces a version-controlled
artifact the next stage reads.** You stay accountable for judgment calls
(what to build, whether the plan is right, whether it merges); Claude does the
work in between.

```
brief.md  →  plan.md  →  code + tests  →  PR
 (Brief)     (Plan)      (Build)          (Ship)
```

Every session opens by telling you which stage the current branch is in and
what's next; **`/sdlc`** re-answers that any time you ask. The stage table and
rules are in `.claude/skills/sdlc/SKILL.md`.

## Prerequisites

- **git**
- **[Claude Code](https://claude.com/claude-code)** (the `claude` CLI)
- **python3** — the hooks in `.claude/hooks/` parse tool-call data with it,
  unconditionally, regardless of your project's stack. Without it, every
  Edit/Write/Bash call gets blocked by a raw shell error instead of the
  hook's actual guardrail message. The docs check
  (`.claude/skills/document/doc-check.py`) and the autopilot are written
  in it too.
- **[`gh`](https://cli.github.com)**, authenticated — the default branch is
  PR-only, so opening PRs is part of the normal flow, starting with
  bootstrap's own setup PR. Without it nothing breaks; you just open each PR
  in a browser from a compare URL instead.
- **Only for a sandboxed autopilot:** `srt` (`npm i -g
  @anthropic-ai/sandbox-runtime`), and on Linux and WSL2 bubblewrap, socat
  and ripgrep. Nothing to install until a project chooses the sandbox, at
  its first `/autopilot`.

## The default branch is PR-only

Nothing lands on the default branch except by merged pull request. On a solo
project that isn't about permission — you're the reviewer — it's about
forcing the diff to be *looked at*, once, in one place, instead of
accumulating as a string of direct commits nobody ever reads back.
`.claude/hooks/default-branch-guard.sh` blocks a direct push from any Claude
session here (escape hatch: `ALLOW_DEFAULT_PUSH=1`, for when you've decided
to take that on).

If this rule stops paying for itself on some project, delete the hook from
`.claude/settings.json`. It's a default, not a law.

## Already have a repo with code?

Don't template a new one: onboard the repo you have with this repo's
plugin. In Claude Code, in that repo:

```
/plugin install skeleton --marketplace syyspe/ai-sdlc-skeleton-personal
/skeleton:onboard
```

It looks first for a process the repo already follows, and lets you decide
whether to adopt this one. Then it installs the skeleton's files without
overwriting the repo's own, merges `CLAUDE.md`, `.claude/settings.json` and
`.gitignore`, fills the placeholders from the code, and leaves everything
uncommitted for you to review. From then on the repo updates with
`/skeleton-update`, like one made from the template. Details:
`plugin/README.md`.

## Getting started with a new project

1. On GitHub, click **Use this template** on this repo → create your new
   repo (clean history, no link back to this skeleton).
2. Clone it locally.
3. Run `claude` in it, then run **`/bootstrap`**. Setup starts right away,
   one question at a time (project name, purpose, tech stack, commands).
   For a known stack (Next.js, Django, React+Vite, plain Node/TS) it
   offers to scaffold the project too, then fills in every `<placeholder>`
   across `CLAUDE.md`, `README.md`, `REVIEW.md`, and `.claude/hooks/`. If
   you forget, any first message will still trigger it — an unconfigured
   clone is detected automatically — but `/bootstrap` is the reliable way
   to kick it off. Re-run any time (e.g. if the stack changes later). It
   ends by putting the setup on a `bootstrap-setup` branch and opening a
   PR — the default branch is PR-only here, and setup is no exception.
4. **Merge that setup PR**, then tell Claude. It pulls the default branch
   and walks you into Stage 1. The merge has to happen first: the
   `.claude/.bootstrapped` marker must be tracked and reachable from the
   default branch, or parallel worktrees look unconfigured and re-bootstrap
   themselves, and any branch you fork before the merge carries the whole
   scaffold in its diff.
5. **You're in the loop.** Bootstrap shows the four-stage map, asks what you
   want to build first, and writes your first `brief/<slug>.md` with you on
   a new branch.
6. *(Optional)* set the `ANTHROPIC_API_KEY` secret on the new GitHub repo
   (Settings → Secrets → Actions) so `.github/workflows/claude-review.yml`
   can review your PRs automatically. Without it the workflow skips cleanly
   and explains itself in the run summary — your PRs stay green, they just
   don't get automated review until you opt in. `/review` in a local session
   covers the same `REVIEW.md` passes with no key and no CI minutes — see
   that file. Note that the key is billed to whoever owns it: turning this on
   means you pay for a review of every PR on that repo. It's opt-in per repo
   for that reason, rather than something bootstrap switches on for you.
7. *(Optional)* **Trim or extend `.claude/skills/`** with anything specific
   to this project that `CLAUDE.md` is the wrong place for.

Bootstrap deliberately leaves the `brief/` and `plans/` templates alone —
those fill in from real use, not initial setup.

### Maintaining this skeleton itself

This repo needs to be marked as a **GitHub template repository** for step 1
above to work: `gh repo edit <owner>/<repo> --template`, or Settings →
General → check "Template repository". One-time setup, done once this repo
is pushed.

Changes to the skeleton itself don't use the sdlc: their brief, plan and
docs go in `meta/`, by the `meta` skill (`.claude/skills/meta/SKILL.md`).
`meta/CHANGELOG.md` says what each version changed and how a repo made from
it takes the change. Bootstrap deletes both from a new project.

## Working on something

Run `/sdlc` and Claude tells you where the current branch stands and what to
do next. The instructions for each stage are in `.claude/skills/sdlc/stages/`,
and the reasoning behind the process is in
`.claude/skills/sdlc/session-economy.md`. Working on more than one thing at a
time? Use the `worktree` skill (`.claude/skills/worktree/SKILL.md`) instead of
switching branches in place.

## Running a brief unattended

The autopilot takes a committed brief to an open draft PR without
asking you anything: it plans, has the plan checked, builds test by test,
verifies, reviews, updates the docs and opens the PR. A plain Python program
decides when each stage is done, from git and from test runs it does itself,
never from what an agent says. It never merges: you read the PR.

It needs Linux or WSL (macOS is untested), `claude` and `gh` logged in, a
GitHub remote, and a project that is set up (`/bootstrap`, merged) with a Test
command that passes.

1. **Run `/autopilot add a CSV export`**, with your own words for the work.
   Claude writes the brief with you, on a branch of its own, and settles
   whatever only you can decide, since nobody can be asked later. For a brief
   you have already (from `/sdlc`), `/autopilot 007-csv-export` checks it.
2. **Say yes when it offers to start the run.** The run goes on in the
   background of that session, which tells you when a stage changes or a check
   fails, and helps you on if the run stops. Keep the session open.

   Or say no, and start it yourself in a terminal, from the main checkout.
   Ctrl-C stops it cleanly:

   ```
   python3 .claude/autopilot/run.py 007-csv-export
   ```

   Either way it works in a worktree beside your checkout, so you can go on
   working.
3. **Read the PR**, its Assumptions first: those are the decisions made
   without you. Then open its proof page, `.autopilot/proof/007-csv-export.html`:
   the change running, as the plan said it would be shown. For a command-line
   tool that's commands and their output; for a web UI, with an `E2E:`
   command, the screenshots its e2e tests took. The program ran them on the
   reviewed commit, not an agent. The page stays on your machine. Mark the
   PR ready and merge it, or close it. The autopilot doesn't follow up on a PR;
   changes to it are yours, in the worktree.

   The run ends by printing these steps with your paths filled in, and the
   commands that clean up after the merge. They are in the run's `run.md` too.

**If it stops**, it says why: an agent needs a decision, a check kept failing,
or a limit was reached. Sort that out and run the same command again; it
continues from the last commit that passed. `/autopilot` helps with that too,
and you can take the stream over by hand at any commit.

**What it costs.** In trials on a very small Python project, two small features
took about 5 minutes and 1 USD each on Sonnet, and a larger one 20 minutes and
6 USD on Opus. A larger codebase costs more. By default one run stops at 25
USD.
`.claude/autopilot/config.json` sets the limits per stage and per run, and a
model per stage if you don't want your default one. On a subscription the USD
figures are list price, not a charge, and the usage window is the real limit:
a run that reaches it stops, and continues after the reset.

**What it may do.** Agents run in Claude Code's `auto` permission mode in a
worktree. They are kept from pushing and from `gh`, though a determined
command could get round that; only the program is meant to do either. The
first `/autopilot` in a project asks whether its runs are sandboxed. If so,
the project's code, run by the agents or by the program, can write only to
the worktree and the caches you allow, can't read your credentials, and
reaches only the hosts you list. If not, it runs with your account, files
and network, and the PR says so: use it then only on projects whose code
and dependencies you trust. The logs in `.autopilot/` stay on your
machine, and can contain anything the agents read.

**Configuring it.** Every setting, and how to choose a stage's model and
effort: [Configuration](.claude/autopilot/README.md#configuration) in the
autopilot's README. The same file says how it works, and every check it makes.

## Documentation

`docs/` describes the code in three tiers — the system, its subsystems, and
the modules whose rules aren't obvious from their code — indexed by
`docs/content-plan.md`, which also says which files count as source.
Bootstrap starts it with the content plan and an architecture page; after
that, Stage 4 has a docs step that updates whatever the change made untrue,
driven by `doc-check.py` (drift, new files with no doc, broken links). Nothing
in it assumes a language: what counts as source is the project's own list of
git paths.

- **`/document audit`** — an independent read of the whole docs tree
  against the code, on demand.
- **`/document-baseline`** — for adopting the skeleton into a repo that
  already has code: an inventory, then the docs written tier by tier until a
  scan finds nothing new, then an audit. Several sessions; it runs only when
  you type it.

## Repository layout

| Path | Stage | Purpose |
|---|---|---|
| `brief/` | 1. Brief | Problem framing + requirements, one file per piece of work |
| `plans/` | 2. Plan | Implementation plans, one per branch/PR, committed as the audit trail |
| `docs/` | 2, 4 | The code described in three tiers, indexed by `docs/content-plan.md`; read in Plan, updated in Ship |
| `CLAUDE.md` | all | Project knowledge Claude reads every session |
| `.claude/skills/` | 2–3 | Triggered policy skills |
| `.claude/skills/sdlc/` | all | `/sdlc` — which stage the branch is in, and what's next |
| `.claude/skills/document/` | 4 | `/document` — keeps `docs/` in step with the code; templates and `doc-check.py` |
| `.claude/skills/document-baseline/` | — | `/document-baseline` — documents an existing codebase; only when asked |
| `.claude/autopilot/` | 2–4 | The autopilot: runs a committed brief to a draft PR unattended |
| `.claude/skills/autopilot/` | 1 | `/autopilot` — writes or checks a brief for an unattended run, starts it, helps with one that stopped |
| `.claude/hooks/` | 3, 4 | Deterministic guardrails and approval gates |
| `.claude/scripts/` | — | `private-net.sh` — runs a test command with its own ports, for tests that run out of them under WSL |
| `.claude/agents/` | 2–4 | Subagents for repeated tasks (verification, docs audit), and the autopilot's agents |
| `.claude/settings.json` | all | Wires hooks into tool events |
| `.claude/skeleton.json` | — | Which skeleton version this repo came from, where that skeleton lives, and which of its files the project owns |
| `.claude/skills/skeleton-update/` | — | `/skeleton-update` — takes the repo to a newer skeleton version, one PR per update |
| `REVIEW.md` | 4. Ship | PR review policy — read by the CI workflow and by local `/review`, not by the built-in `/code-review` |
| `.github/workflows/claude-review.yml` | 4. Ship | Optional CI that runs `REVIEW.md`'s passes on every PR |

## What this skeleton deliberately leaves out

- No language/stack is assumed — commands in `CLAUDE.md` and hook scripts are
  placeholders you fill in.
- **No approval workflow.** No `status: draft|approved`, no sign-off lines,
  no roles. You approve things by committing them.
- **No monitoring loop.** The upstream playbook closes Stage 6 back to Stage
  1 via SLO control bands and on-call routing. That needs a metrics stack and
  a rotation; a personal project has neither. When something breaks, you
  notice, and you write a brief.
- **No agent-config eval suite.** The playbook regression-tests `CLAUDE.md`
  and `.claude/**` with a 20–50 task eval suite in CI. That's a real
  practice, and it's real work to maintain — out of proportion here. The
  substitute is the "Things Claude gets wrong here" section of `CLAUDE.md`:
  when a mistake recurs, write it down there.

## License

[MIT](LICENSE). Copy it, fork it, sell whatever you build with it.

`LICENSE` gets copied into every repo made from this template, which is
almost certainly not what you want downstream — **replace it with your own
before your project goes anywhere.** The scaffolding here isn't the part
you'll want to license to anyone.
