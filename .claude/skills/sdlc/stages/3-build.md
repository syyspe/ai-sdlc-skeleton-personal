# Stage 3 — Build

Implement the work order in `plans/<slug>.plan.md`.

Before editing, read the docs that describe the code you're about to change:
the `patterns.md` and module pages whose `<!-- sources: ... -->` line covers
one of the plan's Affected files, by naming the file or a directory above
it (`grep -rn 'sources:' docs/` lists them all). They record the rules the
code enforces and the ways it already does things, so new code follows them
instead of inventing its own. Read only those pages, not the whole tree. If
a page and the code disagree, the code decides: add the page to the plan's
Docs section, in the same commit as the code, so Stage 4's docs step
corrects it.

- `simple-code` applies from the first line, not as a cleanup pass afterwards.
  `error-handling` applies the same way to anything that can fail, and
  `logging` to anything that logs. For UI work, `frontend-design` too, if the
  session lists it, following `CLAUDE.md`'s `UI:` line.
- For a bug fix, commit the failing test *before* the fix, and don't edit it
  while fixing.
- If the implementation departs from the plan, update `plans/<slug>.plan.md`
  in the same commit.

The stage ends at that commit. No verification command, `verifier` or
`/review` here — those are Stage 4.

Then hand off: `SKILL.md` "Handing off".
