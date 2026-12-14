"""Commands the runner runs itself, and the exception that ends a run."""

import os
import signal
import subprocess
import tempfile

# Only there so that a hung test command can't hold a run forever.
COMMAND_MINUTES = 30
TAIL = 4000


class Stopped(Exception):
    """The run can't go on. The message tells the user why."""


def run_command(command, cwd):
    """Runs a shell command. Returns its exit code and the end of its output."""
    with tempfile.TemporaryFile() as output:
        process = subprocess.Popen(
            command, shell=True, cwd=cwd, stdin=subprocess.DEVNULL,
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
