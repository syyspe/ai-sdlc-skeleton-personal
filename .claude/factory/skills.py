"""Which skills a build has to load, and whether the session loaded them."""

import json

from documents import has_line


def wanted_skills(plan):
    """In the order the agent is told to load them."""
    wanted = {
        "simple-code": True,
        "error-handling": has_line(plan, "Tests", "Failure cases"),
        "logging": has_line(plan, "Contracts", "Logging"),
        "frontend-design": has_line(plan, "Contracts", "UI"),
    }
    return [name for name, applies in wanted.items() if applies]


def skills_not_loaded(wanted, stream_path):
    """Read off the session's log. A skill the session doesn't have, such as
    one from a plugin that isn't installed, isn't asked for."""
    listed, loaded = set(), set()
    for line in stream_path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("subtype") == "init":
            listed.update(map(bare, event["skills"]))
        result = event.get("tool_use_result")
        if isinstance(result, dict) and result.get("success") and "commandName" in result:
            loaded.add(bare(result["commandName"]))
    return [name for name in wanted if name in listed - loaded]


def bare(name):
    """A plugin's skill is listed as plugin:skill."""
    return name.rpartition(":")[2]
