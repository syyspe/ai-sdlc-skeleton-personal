"""The sandbox the project's code runs in, when config.json says "sandbox": true.

One policy, written into the run directory in two forms: sandbox-srt.json for
the commands the runner runs itself, through `srt` (@anthropic-ai/sandbox-runtime),
and sandbox-claude.json for the agents' sessions, through `--settings`. The run
directory isn't writable inside the sandbox, so no agent can loosen its policy.

What the tools did when tried is in the README, facts 20 to 27.
"""

import json
import tempfile
from dataclasses import dataclass
from pathlib import Path

# Where the usual tools keep credentials. Literal paths: on Linux, srt skips
# globs.
DENY_READ = (
    "~/.ssh", "~/.aws", "~/.azure", "~/.config/gcloud", "~/.config/gh",
    "~/.gnupg", "~/.netrc", "~/.git-credentials", "~/.npmrc", "~/.pypirc",
    "~/.docker", "~/.kube", "~/.claude", "~/.claude.json",
)  # fmt: skip
# Credentials in the environment. srt passes the environment through (fact 20).
SECRET_VARS = (
    "GH_TOKEN", "GITHUB_TOKEN", "ANTHROPIC_API_KEY",
    "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
)  # fmt: skip


@dataclass
class Sandbox:
    srt: Path  # srt's settings file
    claude: Path  # the settings file the sessions get


def write_policy(config, worktree, run_dir):
    """Returns the Sandbox, or None when the runs aren't sandboxed."""
    if not config["sandbox"]:
        return None
    common = worktree.git("rev-parse", "--path-format=absolute", "--git-common-dir")
    files = {
        # A worktree commits into the main checkout's git directory (fact 22).
        "allowWrite": [str(worktree.path), common, tempfile.gettempdir(), *config["writable"]],
        # Both would run later in the user's own checkout.
        "denyWrite": [f"{common}/hooks", f"{common}/config"],
        "denyRead": list(DENY_READ),
    }
    srt = {
        # srt refuses a file without deniedDomains (fact 20).
        "network": {"allowedDomains": config["network"], "deniedDomains": []},
        "filesystem": files,
    }
    claude = {
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "filesystem": files,
            "network": {"allowedDomains": config["network"], "strictAllowlist": True},
            "credentials": {"envVars": [{"name": name, "mode": "deny"} for name in SECRET_VARS]},
        },
        # The Read and Edit tools run outside the sandbox, and follow these.
        "permissions": {"deny": tool_rules(common)},
    }
    sandbox = Sandbox(Path(run_dir) / "sandbox-srt.json", Path(run_dir) / "sandbox-claude.json")
    sandbox.srt.write_text(json.dumps(srt, indent=2), encoding="utf-8")
    sandbox.claude.write_text(json.dumps(claude, indent=2), encoding="utf-8")
    return sandbox


def tool_rules(common):
    """A rule path starting with // is absolute."""
    rules = []
    for path in DENY_READ:
        for tool in ("Read", "Edit"):
            rules += [f"{tool}({path})", f"{tool}({path}/**)"]
    return [*rules, f"Edit(/{common}/hooks/**)", f"Edit(/{common}/config)"]
