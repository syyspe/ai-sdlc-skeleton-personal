"""Commands the runner runs itself, and the exception that ends a run."""

import os
import signal
import subprocess
import tempfile

from sandbox import SECRET_VARS

# Only there so that a hung test command can't hold a run forever.
COMMAND_MINUTES = 30
TAIL = 4000

# What a refusal looks like in a command's output (README, fact 23). A
# refused read looks like any missing file, so it can't be told.
REFUSALS = (
    "Read-only file system", "Operation not permitted",  # a write
    "CONNECT tunnel failed", "host is not on the allow list",  # a host
)  # fmt: skip
REFUSAL_LINES = 10

# The run's Sandbox once preflight has written it, None when its runs aren't
# sandboxed. Set once per run, so that every project command is covered
# without each caller passing it on. The auth checks run before it is set.
_sandbox = None


def sandbox_commands(sandbox):
    """From now on, each command runs in sandbox, a Sandbox or None."""
    global _sandbox
    _sandbox = sandbox


def shell_program(command):
    """The program that runs a shell command, and its environment, None for
    the runner's own. In the sandbox it runs without the credentials."""
    if _sandbox is None:
        return ["sh", "-c", command], None
    env = {name: value for name, value in os.environ.items() if name not in SECRET_VARS}
    return ["srt", "--settings", str(_sandbox.srt), "-c", command], env


class Stopped(Exception):
    """The run can't go on. The message tells the user why."""


def run_program(command, cwd):
    """Runs a program given as a list. Returns the CompletedProcess."""
    return subprocess.run(
        command, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
        encoding="utf-8", errors="replace",
    )  # fmt: skip


def refusal_note(output):
    """For a failed command: what in its output the sandbox may have refused,
    and what to change if the project needs it. "" if nothing."""
    if _sandbox is None:
        return ""
    lines = [line for line in output.splitlines() if any(text in line for text in REFUSALS)]
    if not lines:
        return ""
    return (
        "\n\nThe sandbox may have refused these:\n" + "\n".join(lines[:REFUSAL_LINES])
        + '\nIf the project needs them, add the host to "network" or the path to "writable" '
        "in .claude/autopilot/config.json."
    )  # fmt: skip


def run_command(command, cwd):
    """Runs a shell command. Returns its exit code and the end of its output."""
    program, env = shell_program(command)
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            program, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
            stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
        )  # fmt: skip
        note = ""
        try:
            process.wait(COMMAND_MINUTES * 60)
        except subprocess.TimeoutExpired:
            note = f"\nkilled after {COMMAND_MINUTES} minutes"
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        output.seek(0)
        text = output.read().decode(errors="replace").strip()
    return process.returncode, text[-TAIL:] + note
