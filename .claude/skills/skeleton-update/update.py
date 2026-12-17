"""Updates a project from the skeleton it was made from.

Run from anywhere in the project:
    python3 .claude/skills/skeleton-update/update.py status
    python3 .claude/skills/skeleton-update/update.py plan <version>

SKILL.md beside this file has the whole flow.
"""

import os
import sys

from classify import classify
from skeleton import Stop, fetch_versions, git, prepare, read_marker, tag, version_key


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


def show(rows):
    for kind, path, reason in rows:
        print(f"{kind}: {path} ({reason})")


def plan(target):
    show(classify(prepare(target)))


COMMANDS = {"status": status, "plan": plan}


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
