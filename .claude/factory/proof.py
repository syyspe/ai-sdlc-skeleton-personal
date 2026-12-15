#!/usr/bin/env python3
"""Proof: what the change looks like when it runs.

The runner runs the commands of the plan's Proof section itself, on the
finished build, and writes what they printed into one HTML page. No agent's
word is taken for it. By hand, for Stage 4, in the checkout it's run from:

    python3 .claude/factory/proof.py 007-csv-export

Exits 0 when every command succeeded, 1 when one didn't, 2 when it couldn't
start. The page goes to .factory/proof/<slug>.html in the main checkout.
"""

import os
import shutil
import signal
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import page
from documents import numbered, proof_entries, sections
from gates import Result
from repo import Repo
from shell import Stopped

FACTORY = Path(__file__).resolve().parent
GATE = "the proof commands succeed"
PROOF_MINUTES = 5
KEEP = 20000  # characters of each output on the page; its end is kept


@dataclass
class Shown:
    """One entry of the plan's Proof section, and what running it showed."""

    number: int
    item: str  # what the brief says done looks like, for this entry
    command: str  # None when the entry says there's nothing to run
    look_for: str
    exit_code: int = None
    stdout: str = ""
    stderr: str = ""

    @property
    def failed(self):
        return self.command is not None and self.exit_code != 0


def proof_gate(job):
    """Passes when every command exits 0. Writes the page into the run's logs
    and its latest copy."""
    tree = job.worktree
    shown = collect(tree, job.slug)
    if not shown:
        return Result(GATE, output=nothing_to_prove(tree, job.slug))
    pages = [job.run.dir / "proof.html", latest_page(job.repo, job.slug)]
    write(pages, job.slug, tree.head(), shown)
    output = f"{summary(shown)}\n\nThe page: {pages[1]}"
    return Result(GATE, failures(shown, job.plan), output=output)


def collect(tree, slug):
    """Runs each entry in the tree, then puts the tree back as committed."""
    plan = tree.read("HEAD", f"plans/{slug}.plan.md")
    brief = tree.read("HEAD", f"brief/{slug}.md") or ""
    done = numbered(sections(brief).get("What done looks like", ""))
    items = dict(item.split(". ", 1) for item in done)
    shown = []
    try:
        for number, command, look_for in proof_entries(plan):
            item = " ".join(items.get(str(number), "(the brief has no such item)").split())
            shown.append(run(Shown(number, item, command, look_for), tree.path))
    finally:
        tree.git("reset", "--quiet", "--hard")
        tree.git("clean", "--quiet", "--force", "-d")
    return shown


def run(entry, cwd):
    """Fills in what the entry's command printed and its exit code."""
    if entry.command is None:
        return entry
    process = subprocess.Popen(
        ["sh", "-c", entry.command], cwd=cwd, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
    )  # fmt: skip
    try:
        out, err = process.communicate(timeout=PROOF_MINUTES * 60)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        out, err = process.communicate()
        err += f"\nkilled after {PROOF_MINUTES} minutes".encode()
    entry.exit_code = process.returncode
    entry.stdout = out.decode(errors="replace")[-KEEP:]
    entry.stderr = err.decode(errors="replace")[-KEEP:]
    return entry


def failures(shown, plan):
    """The gate's problem, worded for the build session's rework."""
    failed = [entry for entry in shown if entry.failed]
    if not failed:
        return ""
    reports = [
        f"{entry.number}. `{entry.command}` exited {entry.exit_code}:\n"
        f"{(entry.stderr or entry.stdout).strip()[-2000:]}"
        for entry in failed
    ]  # fmt: skip
    return (
        f"the runner ran the commands of {plan}'s Proof section on the finished "
        "build, and these failed. Fix the code so they succeed. The Proof "
        "section may not change: if a command there is wrong, report blocked.\n\n"
        + "\n\n".join(reports)
    )


def summary(shown):
    """A line per entry, for the PR."""
    lines = []
    for entry in shown:
        if entry.command is None:
            lines.append(f"{entry.number}. {entry.look_for}")
            continue
        verdict = f"failed, exit {entry.exit_code}" if entry.failed else "ran"
        lines.append(f"{entry.number}. `{entry.command}`: {verdict}. Look for: {entry.look_for}")
    return "\n".join(lines)


def nothing_to_prove(tree, slug):
    text = sections(tree.read("HEAD", f"plans/{slug}.plan.md")).get("Proof")
    return text or "The plan has no Proof section."


def write(paths, slug, commit, shown):
    paths[0].parent.mkdir(parents=True, exist_ok=True)
    paths[0].write_text(page.render(slug, commit, shown), encoding="utf-8")
    for path in paths[1:]:
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(paths[0], path)


def latest_page(repo, slug):
    return repo.main_checkout() / ".factory/proof" / f"{slug}.html"


def by_hand(slug):
    """The same page from the checkout this runs in, for Stage 4."""
    tree = Repo(FACTORY.parent.parent)
    if dirt := tree.dirt():
        raise Stopped(f"commit or stash first: the commands run on what is committed\n{dirt}")
    if tree.read("HEAD", f"plans/{slug}.plan.md") is None:
        raise Stopped(f"plans/{slug}.plan.md isn't committed here")
    shown = collect(tree, slug)
    if not shown:
        print(nothing_to_prove(tree, slug))
        return 0
    path = latest_page(tree, slug)
    write([path], slug, tree.head(), shown)
    print(f"{summary(shown)}\n\nThe page: {path}")
    return 1 if any(entry.failed for entry in shown) else 0


def main(args):
    if len(args) != 1:
        print("usage: python3 .claude/factory/proof.py <slug>", file=sys.stderr)
        return 2
    try:
        return by_hand(args[0])
    except Stopped as stop:
        print(stop, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
