"""Reads briefs and plans: sections, placeholders, steps and paths."""

import re


def sections(text):
    """Heading -> body, for every `## ` heading."""
    parts = re.split(r"^## +(.+?) *$", text, flags=re.MULTILINE)
    return {name: body.strip() for name, body in zip(parts[1::2], parts[2::2])}


def placeholders(text, template):
    """What of the template was left unfilled in the text: whole lines, and
    <phrases like this>. A single word in angle brackets is too common in
    real prose to count on its own."""
    lines = {
        line.strip()
        for line in template.splitlines()
        if "<" in line or line.rstrip().endswith("...")
    }
    left = [line.strip() for line in text.splitlines() if line.strip() in lines]
    flat = " ".join(text.split())
    phrases = re.findall(r"<[^<>]*\s[^<>]*>", template)
    left += [
        phrase
        for phrase in (" ".join(phrase.split()) for phrase in phrases)
        if phrase in flat and not any(phrase in line for line in left)
    ]
    return list(dict.fromkeys(left))


def work_steps(plan):
    """The numbered steps of the Work order, each with its whole text."""
    order = sections(plan).get("Work order", "")
    return re.split(r"^(?=\d+\. )", order, flags=re.MULTILINE)[1:]


def affected_paths(plan):
    """The files and directories (ending in /) the plan says it changes: what
    is in backticks before the dash of each bullet."""
    bullets = re.split(r"^- ", sections(plan).get("Affected files", ""), flags=re.MULTILINE)
    paths = set()
    for bullet in bullets[1:]:
        names = re.findall(r"`([^`\s]+)`", bullet.split(" — ")[0])
        paths.update(name for name in names if "/" in name or "." in name)
    return paths


def shared_paths(ours, theirs):
    return sorted(
        {
            max(our, their, key=len)
            for our in ours
            for their in theirs
            if our == their or under(our, their) or under(their, our)
        }
    )


def under(path, directory):
    return directory.endswith("/") and path.startswith(directory)
