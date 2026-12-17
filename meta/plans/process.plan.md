---
brief: meta/brief/process.md
branch: meta-process
date: 2026-12-17
---

# A process for working on the skeleton itself — Plan

## Affected files

- `meta/README.md` — new: what `meta/` is, its layout, and a pointer to the
  meta skill.
- `meta/CHANGELOG.md` — new: 1.0.0 (baseline, `b8125c0`) and 1.1.0 (this
  change).
- `meta/docs/versioning.md` — new: version scheme, entry format,
  skeleton-only list, how the skeleton recognises itself.
- `meta/brief/skeleton-update.md` — new: backlog brief for the update skill.
- `.claude/skills/meta/SKILL.md` — new: the meta process.
- `.claude/skeleton.json` — new: `version`, `source`, `skeleton_only`.
- `.claude/hooks/session-start-check.sh` — recognise the skeleton before the
  bootstrap check.
- `.claude/hooks/session-start-check.test.sh` — the three cases.
- `.claude/skills/bootstrap/SKILL.md` — Step 8 deletes the skeleton-only
  paths.
- `README.md` — "Maintaining this skeleton itself" points at `meta/`; the
  layout table gains `.claude/skeleton.json`.

## Work order

1. `.claude/skeleton.json` and the hook change: when `origin` names the
   `source` repo, say this is the skeleton and point at the meta skill. On
   `meta-<name>`, also show the checklist for `meta/brief/<name>.md` and
   `meta/plans/<name>.plan.md`. Remote matching compares `owner/repo` and
   ignores the scheme (https or ssh) and a trailing `.git`. This check runs
   after the autopilot exit and before the `.bootstrapped` check. — test:
   new cases in `session-start-check.test.sh`:
   - skeleton remote on master, no `.bootstrapped` → "the skeleton itself",
     not bootstrap;
   - skeleton remote in ssh form on `meta-demo` → the meta checklist, with
     `[x]` once its brief is committed;
   - another remote, no `.bootstrapped` → bootstrap.
   Built with a fourth case: a fresh `git init` with no commits still gets
   bootstrap. Moving the branch lookup above the bootstrap check would have
   silenced the hook there, so the lookup stays below it.
2. The meta skill, `meta/README.md`, `meta/docs/versioning.md` and
   `meta/CHANGELOG.md`. — test: none, docs only.
3. Bootstrap's skeleton-only deletion, and the README pointer and table row.
   Bootstrap also deletes README's "Maintaining this skeleton itself"
   section, which would otherwise point a project at a `meta/` it doesn't
   have. The deletion runs on the first bootstrap only, so a re-run can't
   remove a project's own `meta/`.
   — test: none, instructions only.
4. `meta/brief/skeleton-update.md`. — test: none, a brief.

Added after the build, at the user's request: the meta skill tags each
version `v<version>` on its merge commit (and checks for a missing tag at
the start of meta work), so a version names a commit. `v1.0.0` goes on
`b8125c0`, and `v1.1.0` on this branch's merge commit.

## Assumptions

- Meta branches take no number, `meta-<name>`. Meta work has no streams
  listing to order, and the brief's frontmatter carries the date.
- Inside `meta/`, folders are named `brief/` and `plans/` to match the sdlc's.
  They differ by the `meta/` prefix, so names familiar from the sdlc keep
  working.
- The meta process does not keep the sdlc's one-stage-per-session rule (the
  brief's open question). It does keep "plan committed before build".
- The skeleton's verification is every `*.test.sh` in the repo, run with
  bash. There is no CI for them; CI runs only the review workflow.
- This change itself is 1.1.0. It adds `skeleton.json`, which copies cleanly,
  and changes no project-owned file. Bootstrap and README are skeleton-owned
  until bootstrap runs, so this is minor, not major.
- Bootstrap keeps `skeleton.json` and does not edit it. It records which
  version a project came from.

## Tests

- New: three hook cases in `session-start-check.test.sh` (step 1).
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  || echo "FAILED: $t"; done`

## Docs

- New: `meta/docs/versioning.md`, `meta/README.md`.
- Update: `README.md`, "Maintaining this skeleton itself" and the layout
  table.
- The skeleton has no `docs/` of its own (it's the template's), so
  `/document` doesn't apply.

## Proof

1. `ls -R meta` — the layout.
2. `sed -n 1,20p .claude/skills/meta/SKILL.md` — the skill's trigger and
   stages.
3. `cat .claude/skeleton.json`
4. `cat meta/CHANGELOG.md`
5. `sed -n 1,15p meta/docs/versioning.md`
6. `grep -n skeleton_only .claude/skills/bootstrap/SKILL.md`
7. `bash .claude/hooks/session-start-check.test.sh` — the new cases pass.
8. `sed -n 1,12p meta/brief/skeleton-update.md`

## Risks / rollback

- If remote detection misfires in a downstream repo, bootstrap would be
  skipped there. That needs `origin` to name the skeleton's own repo, which a
  template copy doesn't. Revert the hook change to undo.
