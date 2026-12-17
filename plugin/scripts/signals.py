"""Signs that a repo already follows a process of its own. These are only
candidates: the skill reads them and judges which describe one."""

from fnmatch import fnmatch

# Patterns on the lowercased tracked path. In a pattern, * also matches /.
FILES = [
    "contributing*", ".github/contributing*", "docs/contributing*",
    "pull_request_template*", ".github/pull_request_template*", "docs/pull_request_template*",
    "codeowners", ".github/codeowners", "docs/codeowners",
    "agents.md", "claude.md", ".cursorrules", ".github/copilot-instructions.md",
]
FOLDERS = [".claude/", ".cursor/rules/", ".github/instructions/", ".github/ISSUE_TEMPLATE/",
           ".github/workflows/", "docs/", "brief/", "plans/"]
# A folder with one of these names, anywhere.
NAMED = {"adr", "adrs", "decisions", "rfc", "rfcs", "design"}


def file_signals(paths):
    return sorted(p for p in paths if any(fnmatch(p.lower(), pat) for pat in FILES))


def folder_signals(paths):
    found = [folder for folder in FOLDERS
             if any(p.lower().startswith(folder.lower()) for p in paths)]
    named = set()
    for path in paths:
        parts = path.split("/")[:-1]
        named |= {"/".join(parts[:i + 1]) + "/" for i, part in enumerate(parts)
                  if part.lower() in NAMED}
    return found + sorted(named)


def signals(paths):
    """The paths, files then folders, that suggest a process."""
    return file_signals(paths) + folder_signals(paths)
