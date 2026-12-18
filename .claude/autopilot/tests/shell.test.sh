#!/usr/bin/env bash
# Tests for the commands the runner runs itself: how one is stopped, and what
# the sandbox refused it. No network, no cost: srt is the fake in bin/.
#
# Run: bash .claude/autopilot/tests/shell.test.sh

set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/fixture.sh"

# runs <on|off> <command> [limits]: run_command in an empty folder, in the
# sandbox or not. limits: Python on the module `shell`, to shorten them. Sets
# out, code, seconds and left, the files in the folder afterwards.
runs() {
  dir=$(mktemp -d -p "$tmp") fake="$dir/fake"
  mkdir "$fake" "$dir/work"
  SECONDS=0
  out=$(cd "$dir/work" && FAKE_DIR="$fake" python3 - "$SOURCE/.claude/autopilot" "$@" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import shell
from sandbox import Sandbox
if sys.argv[2] == "on":
    shell.sandbox_commands(Sandbox(Path("srt.json"), Path("claude.json")))
shell.STOP_SECONDS = 1
exec("".join(sys.argv[4:]))
code, output = shell.run_command(sys.argv[3], ".")
print(code)
print(output)
PY
  )
  seconds=$SECONDS
  code=${out%%$'\n'*} out=${out#*$'\n'}
  left=$(ls -A "$dir/work")
}
SOON="shell.COMMAND_MINUTES = 0.02"

# alive <file with a pid>: whether that process still runs.
alive() { kill -0 "$(cat "$1")" 2>/dev/null && echo alive; }

for sandbox in on off; do
  runs $sandbox 'echo hello; echo oops >&2; exit 3'
  same "$sandbox: exit code" "$code" 3
  same "$sandbox: output, errors included" "$out" "hello
oops"

  runs $sandbox 'echo started; sleep 60' "$SOON"
  same "$sandbox, out of time: never a pass" "$code" -9
  expect "$sandbox, out of time: output kept" "$out" "started"
  expect "$sandbox, out of time: says so" "$out" "killed after 0.02 minutes"
  same "$sandbox, out of time: no placeholder left" "$left" ""

  runs $sandbox 'trap "" TERM; echo $$ >../pid; while :; do sleep 0.2; done' "$SOON"
  same "$sandbox, ignores SIGTERM: stopped" "$code" -9
  same "$sandbox, ignores SIGTERM: dead" "$(alive "$dir/pid")" ""
  same "$sandbox, ignores SIGTERM: in time" "$([ "$seconds" -lt 10 ] && echo yes)" yes

  runs $sandbox '(trap "" TERM; while :; do sleep 0.2; done) & echo $! >../pid; wait' "$SOON"
  same "$sandbox, child ignores SIGTERM: dead" "$(alive "$dir/pid")" ""
done

finish
