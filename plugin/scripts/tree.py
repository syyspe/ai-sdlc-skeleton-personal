"""The skeleton as the onboard sees it: its version and source, its tag
fetched into the target repo, and which of its files get installed."""

import json
import os
import subprocess
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json"
MARKER = ".claude/skeleton.json"
TAGS = "refs/skeleton/"

# Not installed unless the user takes them: bootstrap is for new projects,
# LICENSE and SECURITY.md are the skeleton's own, the project has its own
# README, dependabot.yml names the skeleton's ecosystems, and the CI review
# workflow is offered at the end.
DEFAULT_DECLINES = [
    ".claude/skills/bootstrap/",
    "LICENSE",
    "SECURITY.md",
    "README.md",
    ".github/dependabot.yml",
    ".github/workflows/claude-review.yml",
]


class Stop(Exception):
    """The onboard can't go on. code is 2 for the repo's state, 1 for git or
    the network."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        raise Stop(1, f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def skeleton():
    """(version, source) the plugin installs. The environment overrides
    them only in tests."""
    plugin = json.loads(PLUGIN.read_text())
    return (os.environ.get("SKELETON_ONBOARD_VERSION", plugin["version"]),
            os.environ.get("SKELETON_ONBOARD_SOURCE", plugin["repository"]))


def tag(version):
    return f"{TAGS}v{version}"


def fetch(version, source):
    """Fetches the version's tag into refs/skeleton/, where /skeleton-update
    looks for it too."""
    result = subprocess.run(
        ["git", "fetch", "-q", "--no-tags", source,
         f"+refs/tags/v{version}:{tag(version)}"],
        capture_output=True, text=True)
    if result.returncode != 0:
        raise Stop(1, f"Can't fetch skeleton v{version} from {source}: "
                      f"{result.stderr.strip()}")
    return tag(version)


def files(ref):
    return git("ls-tree", "-r", "--name-only", ref).splitlines()


def shipped_marker(ref):
    return json.loads(git("show", f"{ref}:{MARKER}"))


def under(path, prefixes):
    """Whether path is one of prefixes, or inside one that ends in /."""
    return any(path == p or (p.endswith("/") and path.startswith(p)) for p in prefixes)


def blocked(path):
    """Whether the target has something at path, or a file where one of its
    folders would go."""
    parts = path.split("/")
    parents = ["/".join(parts[:i]) for i in range(1, len(parts))]
    return (os.path.lexists(path)
            or any(os.path.lexists(p) and not os.path.isdir(p) for p in parents))


def candidates(ref):
    """The skeleton files the onboard installs where nothing is in the way."""
    skip = shipped_marker(ref)["skeleton_only"] + DEFAULT_DECLINES + [MARKER]
    return [path for path in files(ref) if not under(path, skip)]


def split(ref):
    """(installable, clashes) among the candidates."""
    paths = candidates(ref)
    clashes = [path for path in paths if blocked(path)]
    return [path for path in paths if path not in clashes], clashes
