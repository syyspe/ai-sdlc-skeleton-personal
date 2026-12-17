"""Onboards an existing repo onto the skeleton, at the plugin's version.

Run from anywhere in the target repo:
    python3 onboard.py check
    python3 onboard.py install
    python3 onboard.py merge-settings
    python3 onboard.py merge-gitignore

The onboard skill (../skills/onboard/SKILL.md) has the whole flow. Exit 2
means the repo's state stops the onboard, 1 that git or the network did.
"""

import os
import sys

from merge import merge_gitignore, merge_settings
from signals import signals
from tree import DEFAULT_DECLINES, MARKER, Stop, fetch, git, skeleton, split, tag


def repo_id(url):
    """owner/repo of a remote, whatever its scheme."""
    url = url.strip().rstrip("/").removesuffix(".git").replace(":", "/")
    return "/".join(url.split("/")[-2:]).lower()


def refuse(source):
    """Stops when the repo isn't one to onboard: changes uncommitted, already
    on the skeleton, or the skeleton itself."""
    if git("status", "--porcelain", "--untracked-files=no"):
        raise Stop(2, "There are uncommitted changes. Commit or stash them first, "
                      "so the onboard's changes are the only ones to review.")
    if os.path.lexists(MARKER):
        raise Stop(2, f"This repo already has {MARKER}: it is on the skeleton. "
                      "Run /skeleton-update to take a newer version.")
    origin = git("remote", "get-url", "origin", check=False)
    if origin and repo_id(origin) == repo_id(source):
        raise Stop(2, "This is the skeleton itself (origin is its source): "
                      "nothing to onboard.")


def listing(title, paths):
    if not paths:
        print(f"{title}: none")
        return
    print(f"{title}:")
    for path in paths:
        print(f"- {path}")


def check():
    """What the onboard would find and do. Writes nothing but the tag's ref."""
    version, source = skeleton()
    refuse(source)
    installable, clashes = split(fetch(version, source))
    print(f"Skeleton {version} from {source}.\n")
    listing("Process signals", signals(git("ls-files").splitlines()))
    listing("Clashes", clashes)
    listing("Declined by default", DEFAULT_DECLINES)
    print(f"Installs: {len(installable)} files.")


def install():
    """Writes every skeleton file nothing in the repo is in the way of, staged,
    and lists the clashes left for the skill."""
    version, source = skeleton()
    refuse(source)
    ref = fetch(version, source)
    installable, clashes = split(ref)
    if installable:
        git("checkout", ref, "--", *installable)
    print(f"Installed {len(installable)} files.")
    listing("Clashes", clashes)


def fetched():
    """The tag's ref, fetched again only if check or install didn't."""
    version, source = skeleton()
    ref = tag(version)
    if git("rev-parse", "-q", "--verify", ref, check=False):
        return ref
    return fetch(version, source)


def settings():
    """Adds the skeleton's hooks to the repo's own .claude/settings.json."""
    merge_settings(fetched())
    print("Merged the skeleton's hooks into .claude/settings.json.")


def gitignore():
    """Appends the skeleton's .gitignore lines the repo's lacks."""
    missing = merge_gitignore(fetched())
    listing("Added to .gitignore", missing)


COMMANDS = {"check": check, "install": install, "merge-settings": settings,
            "merge-gitignore": gitignore}


def main(args):
    if not args or args[0] not in COMMANDS:
        print(f"usage: onboard.py {{{'|'.join(COMMANDS)}}}", file=sys.stderr)
        return 2
    try:
        top = git("rev-parse", "--show-toplevel", check=False).strip()
        if not top:
            raise Stop(2, "This is not a git repository. The onboard needs one.")
        os.chdir(top)
        COMMANDS[args[0]](*args[1:])
    except Stop as stop:
        print(stop, file=sys.stderr)
        return stop.code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
