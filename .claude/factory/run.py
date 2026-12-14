#!/usr/bin/env python3
"""Takes a stream from its committed brief to a reviewed branch, unattended.

    python3 .claude/factory/run.py 007-csv-export

Exits 0 when the branch is built, verified and reviewed, 1 when the run stopped
(it says why), 2 when it couldn't start. Running it again continues from the last commit.
"""

import fcntl
import re
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import config
from build_stage import build_stage
from gates import GateLog
from plan_stage import plan_stage
from preflight import preflight
from repo import Repo
from session import Run
from shell import Stopped
from verify_stage import verify_stage

FACTORY = Path(__file__).resolve().parent


@dataclass
class Job:
    """One run on one stream."""

    slug: str
    repo: Repo  # the checkout the factory was started from
    config: dict
    run: Run
    gates: GateLog
    worktree: Repo = None  # where the agents work, set by preflight
    start: str = None  # the last commit that passed its gates
    test: str = None  # the project's commands, from its CLAUDE.md
    lint: str = None  # None if it has no linter
    building: bool = False  # code has landed, so the plan isn't checked again
    skills: list = None  # the ones the build has to load

    @property
    def brief(self):
        return f"brief/{self.slug}.md"

    @property
    def plan(self):
        return f"plans/{self.slug}.plan.md"


@contextmanager
def only_run(directory):
    """The lock goes when the process does, however it ends."""
    directory.mkdir(parents=True, exist_ok=True)
    with open(directory / "lock", "w", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as err:
            raise Stopped("the factory is already running on this stream") from err
        yield


def execute(slug, settings):
    repo = Repo(FACTORY.parent.parent)
    main = next(iter(repo.worktrees().values()))
    logs = main / ".factory/runs" / slug
    with only_run(logs):
        run_dir = logs / datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        run = Run(settings, run_dir)
        print(f"Logs: {run_dir}", flush=True)
        job = Job(slug, repo, settings, run, GateLog(run_dir / "gates.jsonl"))
        preflight(job)
        run.work_in(job.worktree)
        try:
            if not job.building:
                plan_stage(job)
            verify_stage(job, build_stage(job))
        finally:
            used = run.meter.used
            print(f"Used: {used['turns']} turns, ${used['usd']:.2f}, {used['minutes']:.0f} min")
    print(
        f"\n{job.plan} is built, verified and reviewed. The factory can't ship yet: "
        f"start a session in {job.worktree.path} for Stage 4's sync, docs and PR."
    )


def main(args):
    if len(args) != 1 or not re.fullmatch(r"[0-9]{3}-[A-Za-z0-9._-]+", args[0]):
        print("usage: python3 .claude/factory/run.py <slug, like 007-csv-export>", file=sys.stderr)
        return 2
    try:
        execute(args[0], config.load(FACTORY / "config.json"))
    except config.ConfigError as err:
        print(err, file=sys.stderr)
        return 2
    except Stopped as stop:
        print(f"\nStopped: {stop}\n\nTo continue, sort that out and run the same command again.")
        return 1
    except KeyboardInterrupt:
        print("\nStopped by the user. Run the same command again to continue.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
