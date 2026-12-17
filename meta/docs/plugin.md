# The plugin

The skeleton reaches a new project as a template. A repo that already has
code reaches it through the plugin, whose one command, `/skeleton:onboard`,
installs the skeleton into it. User docs: `plugin/README.md`.

## Layout

- `.claude-plugin/marketplace.json` — this repo is a marketplace,
  `ai-sdlc-skeleton`, with one plugin, `skeleton`, from `./plugin`.
- `plugin/.claude-plugin/plugin.json` — `version` equals
  `.claude/skeleton.json`'s, `repository` equals its `source`.
  `plugin/scripts/onboard.test.sh` fails when they differ; the meta skill's
  Ship step sets both.
- `plugin/skills/onboard/` — the skill.
- `plugin/scripts/` — `onboard.py` (the commands), `tree.py` (the tag and
  which files install), `signals.py` (signs of an existing process),
  `merge.py` (`settings.json`, `.gitignore`).

Both `.claude-plugin/` and `plugin/` are on `skeleton_only`: bootstrap
deletes them from a new project and updates skip them.

## Why an installer, not a runtime

The plugin installs files and is then done with. The repo gets its own copy
of the process, the same as a project made from the template, and updates
with `/skeleton-update`. Running the process from the plugin was rejected
(`meta/brief/brownfield-onboard.md`): the hooks would stop being guardrails,
since a plugin runs only for whoever installs it and anyone can turn it off,
and every downstream repo would have to migrate.

## Where the files come from

The onboard fetches the tag of the plugin's version from `repository` into
the repo as `refs/skeleton/v<version>`, where `/skeleton-update` looks too,
and installs from it. It never reads the plugin's own installed copy. So
what it installs is exactly the tagged skeleton, and a version merged but
not yet tagged can't be onboarded: `check` says the tag is missing.

## What it doesn't install

`tree.py`'s `DEFAULT_DECLINES`: bootstrap, `LICENSE`, `SECURITY.md`,
`README.md`, `.github/dependabot.yml`, and the CI review workflow unless the
user takes it. They, and any file the project keeps as its own, go on the
marker's `declined` list (`versioning.md`). When the skeleton adds a file
that a brownfield repo shouldn't get, add it to `DEFAULT_DECLINES`.

## Testing

`onboard.test.sh` builds a throwaway skeleton with a tag and runs the
commands in brownfield repos beside it. `SKELETON_ONBOARD_SOURCE` and
`SKELETON_ONBOARD_VERSION` point it at the fixture; nothing else reads
them. The skill itself is instructions, and is tried by hand
(`meta/plans/brownfield-onboard.plan.md`, Proof).
