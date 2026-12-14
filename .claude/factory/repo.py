"""Git, for the runner: one checkout, and the worktree a run works in."""

import subprocess
from pathlib import Path

from shell import Stopped

DEFAULT = "origin/HEAD"


class Repo:
    def __init__(self, path):
        self.path = Path(path)

    def call(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.path, capture_output=True,
            encoding="utf-8", errors="replace",
        )  # fmt: skip

    def git(self, *args):
        done = self.call(*args)
        if done.returncode:
            raise Stopped(f"git {' '.join(args)} failed: {done.stderr.strip()}")
        return done.stdout.strip()

    def ok(self, *args):
        return self.call(*args).returncode == 0

    def read(self, ref, path):
        """The file as committed in ref, None if it isn't there."""
        done = self.call("show", f"{ref}:{path}")
        return None if done.returncode else done.stdout

    def has_branch(self, name):
        return self.ok("show-ref", "--verify", "--quiet", name)

    def head(self):
        return self.git("rev-parse", "HEAD")

    def dirt(self):
        return self.git("status", "--porcelain")

    def worktrees(self):
        """Branch -> path, the main checkout first. A detached one is listed
        under its path."""
        found = {}
        for entry in self.git("worktree", "list", "--porcelain").split("\n\n"):
            lines = dict(line.partition(" ")[::2] for line in entry.splitlines())
            path = lines["worktree"]
            found[lines.get("branch", path).removeprefix("refs/heads/")] = Path(path)
        return found

    def changed_since(self, start):
        """Files the commits after `start` touch."""
        return self.git("diff", "--name-only", "--no-renames", start, "HEAD").splitlines()

    def code_since(self, plan):
        """Whether anything but briefs and plans was committed after the plan."""
        added = self.git("log", "--diff-filter=A", "--format=%H", "-1", "--", plan)
        others = (".", ":(exclude)brief", ":(exclude)plans")
        return bool(self.git("log", "--format=%H", f"{added}..HEAD", "--", *others))

    def set_aside(self, branch, commit, patch):
        """Puts the worktree on `branch` at `commit`, clean. What that takes
        away goes to the file `patch`. Returns whether there was anything."""
        self.git("add", "--all")
        lost = self.call("diff", "--cached", "--binary", commit).stdout
        if lost:
            patch.write_text(lost, encoding="utf-8")
        self.git("checkout", "--quiet", "--force", "-B", branch, commit)
        return bool(lost)


def stream_ref(repo, slug):
    """Where the stream is now: its branch, or the default branch if it hasn't
    started."""
    if repo.has_branch(f"refs/heads/{slug}"):
        return slug
    if repo.has_branch(f"refs/remotes/origin/{slug}"):
        return f"origin/{slug}"
    return DEFAULT


def open_worktree(repo, slug):
    """The stream's worktree, beside the main checkout as the worktree skill
    has it. Created if it isn't there."""
    checkouts = repo.worktrees()
    main = next(iter(checkouts.values()))
    path = main.with_name(f"{main.name}-{slug}")
    used = checkouts.get(slug)
    if used == repo.path and used == path:
        raise Stopped(f"start the factory from {main}, not from the stream's own worktree")
    if used and used != path:
        raise Stopped(
            f"branch {slug} is checked out in {used}. The factory works in a "
            "worktree of its own: switch that checkout to another branch first"
        )
    if used and not path.is_dir():
        raise Stopped(f"{path} was deleted by hand: run `git worktree prune` first")
    if not used:
        ref = stream_ref(repo, slug)
        target = [slug] if ref == slug else ["--no-track", "-b", slug, ref]
        options, commit = target[:-1], target[-1]
        repo.git("worktree", "add", "--quiet", *options, str(path), commit)
    return Repo(path)
