"""What has to hold before an agent is started. No agent can fix any of it."""

import re

from documents import placeholders
from gates import Result, command_gate
from repo import DEFAULT, open_worktree, stream_ref
from shell import Stopped

STAGE = "preflight"
MARKER = ".claude/.bootstrapped"


def preflight(job):
    """Checks the stream and leaves it checked out in job.worktree."""

    def require(result):
        job.gates.require(STAGE, result)

    require(command_gate("claude is logged in", "claude auth status", job.repo.path))
    require(command_gate("gh is logged in", "gh auth status", job.repo.path))
    require(Result("the remote is readable", remote_problem(job.repo)))
    require(Result("the brief is ready", brief_problem(job)))
    worktree = open_worktree(job.repo, job.slug)
    require(Result("the worktree is clean", dirt_problem(worktree)))
    require(Result("the stream isn't past planning", stage_problem(job, worktree)))
    if job.config["setup"]:
        require(command_gate("setup works", job.config["setup"], worktree.path))
    require(command_gate("the tests pass", test_command(worktree), worktree.path))
    leftovers = worktree.dirt()
    require(Result("setup and tests leave the tree clean", leftovers and (
        f"the setup or test command left files behind; ignore them in .gitignore:\n{leftovers}"
    )))  # fmt: skip
    job.worktree = worktree


def remote_problem(repo):
    if not repo.ok("remote", "get-url", "origin"):
        return "there is no remote named origin, and the factory ends in a PR"
    repo.git("fetch", "--quiet", "origin")
    if not repo.ok("rev-parse", "--verify", "--quiet", DEFAULT):
        return "origin's default branch isn't known here: run `git remote set-head origin --auto`"
    return ""


def brief_problem(job):
    ref = stream_ref(job.repo, job.slug)
    if job.repo.read(ref, MARKER) is None:
        return f"{MARKER} isn't committed on {ref}: run /bootstrap, and merge its PR"
    brief = job.repo.read(ref, job.brief)
    if brief is None:
        return f"{job.brief} isn't committed on {ref}"
    template = (job.repo.path / "brief/TEMPLATE.md").read_text(encoding="utf-8")
    left = placeholders(brief, template)
    if left:
        return f"{job.brief} still has template text:\n" + "\n".join(left)
    return ""


def dirt_problem(worktree):
    dirt = worktree.dirt()
    return dirt and f"commit or discard these in {worktree.path}:\n{dirt}"


def stage_problem(job, worktree):
    if worktree.read("HEAD", job.plan) is None or not worktree.code_since(job.plan):
        return ""
    return (
        "code has landed since the plan, and the factory can't build yet: "
        f"continue by hand in {worktree.path}"
    )


def test_command(worktree):
    """CLAUDE.md's Test line may say more after the command."""
    instructions = worktree.read("HEAD", "CLAUDE.md") or ""
    found = re.search(r"^- Test: `([^`]+)`", instructions, flags=re.MULTILINE)
    if not found or found[1].startswith("<"):
        raise Stopped("CLAUDE.md has no test command: fill in its `- Test:` line")
    return found[1]
