"""The gates on a committed plan that need no judgement."""

from documents import affected_paths, placeholders, sections, shared_paths, work_steps
from gates import Result
from repo import DEFAULT

SECTIONS = ("Affected files", "Work order", "Assumptions", "Tests", "Docs")


def stray_work(job):
    """What the agent committed that isn't the plan, or did to the branch."""
    tree = job.worktree
    branch = tree.git("rev-parse", "--abbrev-ref", "HEAD")
    if branch != job.slug:
        return f"the worktree is on {branch}: work on {job.slug}"
    if not tree.ok("merge-base", "--is-ancestor", job.start, "HEAD"):
        return f"commit {job.start[:10]} is gone from the branch: add commits, don't rewrite any"
    others = [path for path in tree.changed_since(job.start) if path != job.plan]
    if others:
        return f"only {job.plan} may change. Undo your changes to:\n" + "\n".join(others)
    return ""


def plan_gates(job):
    tree = job.worktree

    def committed():
        problem = ""
        if tree.read("HEAD", job.plan) is None:
            problem = f"{job.plan} isn't committed"
        elif dirt := tree.dirt():
            problem = f"commit the plan and remove everything else:\n{dirt}"
        return Result("the plan is committed", problem)

    def alone():
        return Result("only the plan changed", stray_work(job))

    def complete():
        template = (job.repo.path / "plans/TEMPLATE.plan.md").read_text(encoding="utf-8")
        return Result("the plan is complete", gaps(tree.read("HEAD", job.plan), template))

    def steps():
        return Result("every step has a test", untested(tree.read("HEAD", job.plan)))

    def overlaps():
        # Which stream goes first is the user's call, so no agent is asked.
        return Result("no overlap with another stream", overlap(job), final=True)

    return [committed, alone, complete, steps, overlaps]


def gaps(plan, template):
    filled = sections(plan)
    problems = [f"section '{name}' is missing or empty" for name in SECTIONS if not filled.get(name)]
    problems += [f"template text left: {text}" for text in placeholders(plan, template)]
    return "\n".join(problems)


def untested(plan):
    steps = work_steps(plan)
    if not steps:
        return "the Work order has no numbered steps (`1. ...`)"
    bad = [step.splitlines()[0] for step in steps if not step.partition("test:")[2].strip(" *`\n")]
    if bad:
        return "these steps don't say `test:` and what it is:\n" + "\n".join(bad)
    return ""


def overlap(job):
    """A stream that the brief's Related streams names is one the user knows
    about, so it doesn't count."""
    tree = job.worktree
    ours = affected_paths(tree.read("HEAD", job.plan))
    known = sections(tree.read("HEAD", job.brief)).get("Related streams", "")
    problems = []
    for slug, plan in plans_in_flight(job).items():
        shared = shared_paths(ours, affected_paths(plan))
        if shared and slug not in known:
            problems.append(f"{slug} also changes {', '.join(shared)}")
    if not problems:
        return ""
    return "\n".join(problems) + (
        f"\nWait for it to merge, or say in {job.brief} under Related streams how "
        "the two fit together"
    )


def plans_in_flight(job):
    tree = job.worktree
    refs = tree.git(
        "for-each-ref", f"--no-merged={DEFAULT}", "--format=%(refname:short)",
        "refs/heads", "refs/remotes/origin",
    )  # fmt: skip
    plans = {}
    for ref in refs.splitlines():
        slug = ref.removeprefix("origin/")
        path = f"plans/{slug}.plan.md"
        # A squash-merged branch still looks unmerged; its plan tells.
        if slug == job.slug or tree.read(DEFAULT, path) is not None:
            continue
        plan = tree.read(ref, path)
        if plan is not None:
            plans[slug] = plan
    return plans
