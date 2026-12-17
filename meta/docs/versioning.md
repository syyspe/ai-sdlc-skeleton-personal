# Versioning the skeleton

The skeleton has a version so that a repo made from it can tell how far
behind it is, and what taking the newer versions would cost.

## The marker: `.claude/skeleton.json`

```json
{
  "version": "1.1.0",
  "source": "https://github.com/syyspe/ai-sdlc-skeleton-personal",
  "skeleton_only": ["meta/", ".claude/skills/meta/"]
}
```

- **`version`**: in the skeleton, the current version. In a downstream repo,
  the version it was made from or last updated to. Bootstrap copies the file
  unchanged.
- **`source`**: the skeleton's own repo. A downstream repo fetches updates
  from here, and the skeleton uses it to recognise itself (below).
- **`skeleton_only`**: paths that exist only in the skeleton. Bootstrap
  deletes them from a new project, and an update must skip them. A path
  ending in `/` is a folder.

The file ships downstream. That is deliberate: it is the one skeleton file a
downstream repo needs to know where it came from.

## Tags

Each version is tagged `v<version>` on the merge commit that brought it to
the default branch (the `meta` skill's step 5). A downstream repo reads the
skeleton as it was at a version with `git fetch <source> tag v<version>`,
then `git show v<version>:<path>`. 1.0.0 is tagged at `b8125c0`.

## The scheme

Semver, counted by what an update costs a downstream repo:

- **Major**: a repo can't take the update without hand work in a file it
  owns. Those are the files bootstrap fills in (`CLAUDE.md`, `README.md`,
  `REVIEW.md`), plus anything else the entry names.
- **Minor**: new capability that copies across cleanly.
- **Patch**: a fix or rewording that copies across cleanly.

When unsure, take the bigger bump. A major version that turns out to need no
hand work costs a reader a minute; a minor that does need it breaks their
repo.

## Changelog entries

`meta/CHANGELOG.md`, newest first, one entry per version:

```markdown
## 1.2.0 — 2026-12-20

What changed, in a sentence or two, for someone deciding whether to take it.
Brief: `meta/brief/<name>.md` (or "none: trivial").

Updating:
- Copy: `<paths that copy verbatim>`
- Merge by hand: `<path>` — `<what to change, and what the repo's own
  edits there are likely to be>`
- Delete: `<paths the version removed>`
- Skip: `<paths the change touched that are skeleton-only>`
- Then: `<anything to run or check afterwards>`
```

Drop an Updating line that has nothing in it. The notes are for the person, or
the update skill, taking the version into a repo whose project-owned files
have drifted from the template. So say what the change *means*, not just which
lines moved. A merge by hand that only says "see diff" is not enough.

## How the skeleton recognises itself

The SessionStart hook (`.claude/hooks/session-start-check.sh`) compares the
`owner/repo` of the `origin` remote with `source`. It ignores https vs ssh and
a trailing `.git`. If they match, the repo is the skeleton:

- the session is pointed at the `meta` skill, never at bootstrap;
- on a `meta-<name>` branch, the hook also shows which of
  `meta/brief/<name>.md` and `meta/plans/<name>.plan.md` are committed.

A repo made from the template has its own remote, so it still gets bootstrap
until `.claude/.bootstrapped` exists.

A fork of the skeleton, such as the team skeleton, should change `source` to
its own repo, or its sessions will get bootstrap.
