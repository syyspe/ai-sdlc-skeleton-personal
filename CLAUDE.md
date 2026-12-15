# Project Instructions for Claude

> Template: replace every `<placeholder>` before use. This file is read by
> Claude at the start of every session in this repo — it's the highest
> leverage file in the whole skeleton. Keep it accurate; stale instructions
> are worse than none.

## Commands

- Build: `<build command>`
- Test: `<test command>`
- Lint: `<lint command>`
- Format: `<format command>`
- E2E: `<end-to-end test command>` — delete this line if the project has no UI

Test is the gate before a PR. E2E is slower and starts its own server; the
verifier, Stage 4 and the software factory run it after Test when it's set.

Expected healthy output for tests: `<e.g. "N passed, 0 failed">`

## Conventions

- Language/runtime: `<language + version>`
- Framework: `<framework + version>`
- Dependency policy: `<e.g. "no new dependencies without approval">`
- `<other hard rules — e.g. "money is always Decimal, never float">`
- `<testing convention — e.g. "every endpoint needs an integration test">`
- Errors: not decided yet. The first plan that adds a boundary (an endpoint,
  a CLI command, external I/O) decides the contract and replaces this line;
  see the `error-handling` skill.
- Logging: not decided yet. Decided in the same plan as `Errors:`, and
  replaces this line; see the `logging` skill.

## Architecture

- `<top-level dir>/` — `<what lives here>`
- `<top-level dir>/` — `<what lives here>`
- `<note on generated code, if any — e.g. "schemas/ is generated, never edit by hand">`
- Details: `docs/architecture.md`; every doc is indexed in
  `docs/content-plan.md` and kept current by the `document` skill.

One line per top-level directory, plus the rules that bind them. How the
code works goes in `docs/`, where drift is checked; this section isn't.

## Things Claude gets wrong here

> Add to this list the second time Claude makes the same mistake — see
> `REVIEW.md` for the review-feedback loop that feeds this section.

- `<example: "don't bump dependency versions without being asked">`
- `<example: "package X is frozen, changes go in package Y">`

## Working agreement

- Nothing gets implemented without a committed plan first — the `sdlc`
  skill's "Rules that don't bend".
- One stage per session: at a stage's commit, hand off and stop — the `sdlc`
  skill's "Handing off".
- Skills in `.claude/skills/` encode policy — check the relevant one
  before starting work that matches its trigger conditions; don't wait to
  be flagged. In particular: `simple-code` applies to every function and
  file you touch while writing or editing code, unconditionally — its
  limits and no-cleverness/no-defensive-code rules are active from the
  first line, not a checklist for after `verifier` or review catches
  something. `error-handling` applies the same way to any code that can
  fail, and the `Errors:` line above is the contract it keeps consistent;
  `logging` likewise for anything that logs, against the `Logging:` line.
- Hooks in `.claude/hooks/` are hard guardrails, not suggestions — if one
  blocks you, that's a signal to stop and check with me, not to work
  around it.
- The default branch is PR-only. Never push to it directly, however small
  the change or however clearly it was asked for — commit on a branch and
  open a PR. `default-branch-guard.sh` enforces this.

## The loop

Four stages, one slug per branch — run `/sdlc`;
`.claude/skills/sdlc/SKILL.md` has the table and the rules, including the
trivial-change exception.

## Session hygiene

- **Prefer reading to a subagent.** Don't use `Explore` for "where does X
  live"; let `verifier` read the diff in Stage 4 rather than re-reading it
  here.
- **Don't resume a cold session.** Stepping away mid-stage: commit what
  exists and start fresh later.

Why: `.claude/skills/sdlc/session-economy.md`.
