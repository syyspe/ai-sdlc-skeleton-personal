"""Updates a project from the skeleton it was made from.

Run from anywhere in the project:
    python3 .claude/skills/skeleton-update/update.py status

The skeleton's version tags are fetched into refs/skeleton/, apart from the
project's own tags. SKILL.md beside this file has the whole flow.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

MARKER = ".claude/skeleton.json"
TAGS = "refs/skeleton/"


class Stop(Exception):
    """The update can't go on. The message says why."""


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        raise Stop(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def repo_id(url):
    """owner/repo of a remote, whatever its scheme."""
    url = url.strip().rstrip("/").removesuffix(".git").replace(":", "/")
    return "/".join(url.split("/")[-2:]).lower()


def read_marker():
    path = Path(MARKER)
    if not path.exists():
        raise Stop(f"No {MARKER}: this repo has no skeleton version to update from.")
    marker = json.loads(path.read_text())
    origin = git("remote", "get-url", "origin", check=False)
    if origin and repo_id(origin) == repo_id(marker["source"]):
        raise Stop("This is the skeleton itself (origin is its source): nothing to update.")
    return marker


def fetch_versions(marker):
    """The skeleton's versions, oldest first, after fetching its tags."""
    git("fetch", "-q", "--no-tags", marker["source"], f"+refs/tags/v*:{TAGS}v*")
    refs = git("for-each-ref", "--format=%(refname)", TAGS).split()
    versions = sorted((ref.removeprefix(TAGS + "v") for ref in refs), key=version_key)
    if marker["version"] not in versions:
        raise Stop(f"The skeleton has no tag v{marker['version']}, so this repo's "
                   "version can't be compared with it.")
    return versions


def tag(version):
    return f"{TAGS}v{version}"


def changelog_entries(newer_than, up_to):
    """The changelog entries after one version up to another, newest first."""
    text = git("show", f"{tag(up_to)}:meta/CHANGELOG.md")
    entries = ["## " + part for part in ("\n" + text).split("\n## ")[1:]]
    low, high = version_key(newer_than), version_key(up_to)
    return [entry.strip() for entry in entries
            if low < version_key(entry.split()[1]) <= high]


def status():
    marker = read_marker()
    newest = fetch_versions(marker)[-1]
    local = marker["version"]
    if local == newest:
        print(f"Skeleton {local}: up to date.")
        return
    print(f"This repo: skeleton {local}. Newest: {newest}.\n")
    print("\n\n".join(changelog_entries(local, newest)))


COMMANDS = {"status": status}


def main(args):
    if not args or args[0] not in COMMANDS:
        print(f"usage: update.py {{{'|'.join(COMMANDS)}}} [version]", file=sys.stderr)
        return 2
    try:
        os.chdir(git("rev-parse", "--show-toplevel").strip())
        COMMANDS[args[0]](*args[1:])
    except Stop as stop:
        print(stop, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
