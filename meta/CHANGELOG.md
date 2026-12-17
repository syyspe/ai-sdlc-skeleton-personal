# Changelog

What changed in each version of the skeleton, and how a repo made from it
takes the change. Newest first. Format and version scheme:
`docs/versioning.md`.

## 1.1.0 — 2026-12-17

The skeleton has a process for changing itself: the `meta` skill, with its
work recorded in `meta/`. It also has a version and this changelog. New
projects get a version marker, `.claude/skeleton.json`. In the skeleton
itself, the session start no longer pushes the session into bootstrap.
Brief: `meta/brief/process.md`.

Updating:
- Copy: `.claude/skeleton.json`, `.claude/hooks/session-start-check.sh`,
  `.claude/hooks/session-start-check.test.sh`,
  `.claude/skills/bootstrap/SKILL.md`.
- Merge by hand: `README.md` — the layout table gains a
  `.claude/skeleton.json` row. Delete the "Maintaining this skeleton itself"
  section if the repo still has it; bootstrap now deletes it from new
  projects.
- Skip: `meta/` and `.claude/skills/meta/`, which are skeleton-only.
- From here on, each version is tagged `v<version>` in the skeleton repo.
- Then: a repo made before 1.1.0 has no marker until it copies
  `.claude/skeleton.json`. After that, the marker says 1.1.0, which is true
  only once everything between the repo's fork point and 1.1.0 is in.
  Finding that fork point is the update skill's job
  (`meta/brief/skeleton-update.md`).

## 1.0.0 — 2026-12-15

The baseline: the skeleton as of `b8125c0` (PR #48, renaming the software
factory to autopilot). It has no version marker of its own, since
`.claude/skeleton.json` arrived in 1.1.0.
