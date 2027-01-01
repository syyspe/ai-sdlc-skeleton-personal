# Fill from the code

Bootstrap asks the user these things, because there is no code yet to read.
Here there is. Read before writing:

- the README;
- the build files and manifests (`package.json`, `pyproject.toml`,
  `requirements*.txt`, `pom.xml`, `build.gradle*`, `go.mod`, `Cargo.toml`,
  `Makefile`, `*.csproj`, and the like);
- CI config (`.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`);
- the top two levels of the tree;
- language and tool versions declared in any of them.

Don't read the files the onboard just installed as if they described the
repo.

## Rules

- Every value comes from a file you read. Never guess a command, a version
  or a convention.
- What you can't find: ask, one question at a time. If the user doesn't
  know either, write `unknown — <what to check>`.
- No counts ("12 services"). They go stale with the first change. Say
  where things live and which pattern they follow.

## CLAUDE.md

Replace every `<placeholder>`:

- **Commands**: Build, Test, Lint, Format, and the expected healthy test
  output, from the manifest and CI. Keep the E2E line only if the repo has
  end-to-end tests, with their command. Test is the one command that must
  pass before a PR: if there are two, name that one and mention the other.
- **Conventions**: language/runtime and framework with their versions,
  the dependency policy if the repo states one, hard rules the repo already
  enforces (lint config, CI checks), the testing convention it follows.
- **`Errors:` and `Logging:`**: only where the code already follows one
  pattern. Read a few boundaries (HTTP handlers, CLI entry points, external
  calls) per the `error-handling` and `logging` skills, and write the pattern
  with a file that shows it. If the code has none, or several that disagree,
  leave the shipped "not decided yet" line, and say so in the report.
- **Architecture**: one line per top-level directory that matters, plus a
  note on generated code. Keep the `Details: docs/architecture.md` line.

Remove the `> Template: …` note under the title and the `<example: …>`
bullets under "Things Claude gets wrong here"; keep that heading and its
`> Add to this list…` note.

## The hooks

Each has a `# TODO` block. Replace it with the value, or with a comment that
says why there is none:

- `.claude/hooks/protected-paths.sh`: `PROTECTED_PATTERNS` for generated
  code, vendored code and build output, as patterns on the absolute path
  (`*/dist/*`). None → `# Disabled: <reason>` and an empty list.
- `.claude/hooks/post-edit-reminder.sh`: the formatter on `$file_path`, if
  the repo has one. Otherwise `# Disabled: <reason>`.
- `.claude/hooks/production-gate.sh`: match the real deploy command, if CI
  or a script shows one. Otherwise `# Kept generic: <reason>` above the
  existing match.

## .claude/autopilot/config.json

Ask nothing, derive:

- `setup`: the command that installs dependencies in a fresh worktree, from
  the lockfile or manifest (`npm ci`, `python3 -m venv .venv &&
  .venv/bin/pip install -r requirements.txt`). Empty if there are none.
  What it creates must be in `.gitignore`.
- `test_files` and `security_paths`: add a pattern where the repo keeps its
  tests or request handling somewhere none of the present ones match. `*`
  also matches `/`.
- `e2e_files`: only if the `E2E:` line was kept. Add it, with patterns for the
  folders that hold the browser tests and their helpers, such as `["e2e/*"]`:
  the proof puts these files on the old code for its before shots.
- Leave the limits and the rest as they are.

## REVIEW.md

Its excluded paths: generated code, what lint or format in CI already
catches, other paths not worth reviewing. Nothing → `none found — <what was
checked>`.

Leave the other skeleton files as shipped, such as the `<add any
thresholds…>` line in `.claude/skills/simple-code/SKILL.md`: a limit the
repo's lint config sets goes in `CLAUDE.md`'s Conventions. The marker claims
only the files the onboard merges or fills, so an edit anywhere else would
stop the first `/skeleton-update`.
