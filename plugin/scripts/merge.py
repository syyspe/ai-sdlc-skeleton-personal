"""Merges the skeleton's settings.json and .gitignore into the repo's own.
Both only add: nothing of the repo's is removed or reordered, and a second
run adds nothing."""

import json
from pathlib import Path

from tree import Stop, git

SETTINGS = ".claude/settings.json"
GITIGNORE = ".gitignore"


def project_file(path):
    file = Path(path)
    if not file.exists():
        raise Stop(2, f"The repo has no {path}: nothing to merge into.")
    return file


def commands(group):
    return {hook.get("command") for hook in group.get("hooks", [])}


def add_group(groups, theirs):
    """Adds theirs' hooks to the group with its matcher, or the group itself
    when the event has none with that matcher."""
    for group in groups:
        if group.get("matcher") == theirs.get("matcher"):
            have = commands(group)
            group.setdefault("hooks", []).extend(
                hook for hook in theirs.get("hooks", []) if hook.get("command") not in have)
            return
    groups.append(theirs)


def merge_settings(ref):
    file = project_file(SETTINGS)
    try:
        ours = json.loads(file.read_text())
    except json.JSONDecodeError as error:
        raise Stop(2, f"{SETTINGS} isn't valid JSON ({error}). Fix it, then run "
                      "merge-settings again.") from error
    theirs = json.loads(git("show", f"{ref}:{SETTINGS}"))
    hooks = ours.setdefault("hooks", {})
    for event, groups in theirs.get("hooks", {}).items():
        for group in groups:
            add_group(hooks.setdefault(event, []), group)
    file.write_text(json.dumps(ours, indent=2, ensure_ascii=False) + "\n")
    git("add", "--", SETTINGS)


def merge_gitignore(ref):
    file = project_file(GITIGNORE)
    text = file.read_text()
    have = {line.strip() for line in text.splitlines()}
    missing = [line for line in git("show", f"{ref}:{GITIGNORE}").splitlines()
               if line.strip() and not line.startswith("#") and line.strip() not in have]
    if missing:
        sep = "" if text.endswith("\n") or not text else "\n"
        file.write_text(text + sep + "\n# From the ai-sdlc-skeleton\n" + "\n".join(missing) + "\n")
    git("add", "--", GITIGNORE)
    return missing
