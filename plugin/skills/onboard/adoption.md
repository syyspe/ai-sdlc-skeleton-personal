# sdlc-adoption.md

A comparison for the team to read before deciding whether to adopt the
sdlc. It is written for people who know their current process and not the
sdlc, so it says what changes for them, in their own terms.

Read the skeleton's side from the tag, not from memory:

- `git show refs/skeleton/v<version>:.claude/skills/sdlc/SKILL.md` (the
  stages and the rules)
- `git show refs/skeleton/v<version>:README.md` (the overview)
- the hooks in `git show refs/skeleton/v<version>:.claude/settings.json`

Read the project's side from the signals step 2 found, and nothing else. A
claim about the current process that no file supports doesn't go in.

## Layout

```markdown
# Adopting the sdlc: what would change

Written by the skeleton's onboard on <date>, against skeleton <version>.
Nothing has been installed yet.

## The process today

A few lines, each with the file it comes from.

## What the sdlc adds

What it brings that the repo doesn't have now. One line each, with what it
costs the team in time or habit.

## What it changes

Where both have a way of doing the same thing (planning, review, branch
rules, docs), the two side by side, and which one would win.

## What it retires

What the team would stop doing, or would have to keep up in two places if
they kept it.

## Conflicts

Rules in the two that can't both hold, e.g. a PR template that asks for
something the sdlc's plan already holds, or CI that rejects the sdlc's
branch names.

## Open questions

What the team would have to decide.
```

Keep it to what someone reads in ten minutes. No recommendation: that is
the team's call.
