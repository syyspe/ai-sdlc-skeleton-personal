---
name: onboard
description: Onboards an existing repo, one that already has code, onto the ai-sdlc-skeleton's process - checks first for a process the repo already follows and lets the user decide, installs the skeleton's files at the plugin's version without overwriting the repo's own, merges CLAUDE.md, settings.json and .gitignore, and fills the placeholders from the code. Use when the user asks to onboard this repo onto the skeleton, adopt the sdlc in an existing codebase, or run /skeleton:onboard. Not for a repo made from the skeleton template; that is /skeleton-update.
---

# Onboard an existing repo onto the skeleton

The target is the repo the session is in. Afterwards it is in the state a
project made from the skeleton is in after bootstrap: its own copy of
`.claude/`, `brief/`, `plans/`, `REVIEW.md` and `CLAUDE.md`, and a marker that
`/skeleton-update` reads. The onboard commits nothing.

`onboard.py` does the parts that must never go wrong silently. Run it from
the repo:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/onboard.py" <command>
```

| Command | What it does |
|---|---|
| `check` | Refuses a repo it shouldn't touch. Fetches the skeleton's tag, then lists process signals, clashes and the default declines. Writes nothing |
| `install` | Writes and stages every skeleton file nothing in the repo is in the way of. Lists the clashes |
| `merge-settings` | Adds the skeleton's hooks to the repo's own `.claude/settings.json` |
| `merge-gitignore` | Appends the skeleton's `.gitignore` lines the repo lacks |
| `marker --owned <path>... --declined <path>...` | Writes `.claude/skeleton.json` and `.claude/.bootstrapped` |

Exit 2: the repo's state stops it. Exit 1: git or the network did. On
either, show the message and stop. Don't retry, and don't install any file
another way.

Ask one question at a time, and wait for the answer.

## 1. Check

Run `check`. It refuses, writing nothing, when the repo:

- isn't a git repo;
- has uncommitted changes;
- already has `.claude/skeleton.json`, which means it is already on the
  skeleton and `/skeleton-update` is the way forward;
- is the skeleton itself.

## 2. An existing process

The signals are only candidates. Read each one: a `CLAUDE.md` that only
lists build commands is no process, but one that says how work is planned
and reviewed is. For `.github/workflows/`, look for rules on branch names,
PR labels or release steps.

If none describes a process, say so in a line and go on to step 3.

Otherwise, list each signal that does, with its path and a line on what it
says. Then ask the user to pick one:

- **Write a comparison.** Write `sdlc-adoption.md` at the repo root, as
  `adoption.md` (beside this file) says. Leave it uncommitted. Then stop, and
  ask whether to go on once they've read it.
- **Stop.** The user compares the two by their own means: another AI
  assistant, reading it themselves, or anything else. Nothing is written.
- **Go on** without a comparison.

The user decides. Don't argue for the sdlc.

## 3. Install

Run `install`. Then take each clash it lists, one at a time:

| Clash | What to do | Marker |
|---|---|---|
| `CLAUDE.md` | Merge it yourself, as below | `project_owned` already lists it |
| `.claude/settings.json` | `merge-settings` | `--owned .claude/settings.json` |
| `.gitignore` | `merge-gitignore` | `project_owned` already lists it |
| anything else | Show both versions (`git show refs/skeleton/v<version>:<path>`) and ask: take the skeleton's (`git checkout refs/skeleton/v<version> -- <path>`), keep the project's, or rename the project's and then take the skeleton's | keep: `--declined <path>`. Kept but merged with the skeleton's by hand: `--owned <path>` |

**Merging `CLAUDE.md`:** start from the skeleton's
(`git show refs/skeleton/v<version>:CLAUDE.md`). Put every line of the
project's file into the section it belongs in, worded as it was. A line that
fits no section goes into a section of its own, under its original heading.
Drop nothing. Then compare: every instruction in the project's original must
still be there.

A skill or agent of the project's with the same name as one of the
skeleton's is a clash like any other. Keeping the project's means the sdlc
uses it in place of the skeleton's: say so when asking.

## 4. Fill from the code

Fill what bootstrap would have asked about, as `fill.md` (beside this file)
says. Every value comes from a file you read. Ask about anything you can't
find, one question at a time.

## 5. The CI review workflow

Offer `.github/workflows/claude-review.yml`. It reviews each PR in CI
against `REVIEW.md`, and needs an `ANTHROPIC_API_KEY` secret in the repo, so
it changes things for everyone who opens a PR. Taken:
`git checkout refs/skeleton/v<version> -- .github/workflows/claude-review.yml`.
`marker` then leaves it off `declined`.

## 6. Marker

Run `marker` with every `--owned` and `--declined` path from step 3.

## 7. Report

Reply with:

- whether a process was found, and what the user chose;
- how many files were installed, and each clash with what was done about it;
- what `CLAUDE.md`'s Commands, `Errors:` and `Logging:` say, a line each;
- each hook's value, or that it was left disabled, and why;
- every placeholder or `unknown — …` still left;
- the hooks in `.claude/settings.json` take effect in the next session;
- the repo has code and probably no `docs/` the `document` skill can keep
  current: offer `/document-baseline`, and don't start it. It is long, and
  documenting the codebase is its own decision;
- review the changes (`git status`, `git diff --cached`), then commit them
  on a branch and open a PR. The default-branch guard is installed, so a
  direct push to the default branch is blocked from the next session on.

Don't commit, branch or push.
