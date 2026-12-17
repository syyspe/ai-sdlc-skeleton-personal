#!/usr/bin/env bash
# Tests for the sandbox: the setting, the policy, and what runs inside it.
# No network, no cost: srt, bwrap, socat and rg are fakes in bin/.
#
# Run: bash .claude/autopilot/tests/sandbox.test.sh

set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/fixture.sh"

# config <python statement on c>: edits the fixture's config.json.
config() {
  python3 - "$1" <<'EOF'
import json, sys
path = ".claude/autopilot/config.json"
c = json.load(open(path))
exec(sys.argv[1])
json.dump(c, open(path, "w"), indent=2)
EOF
}

# stops_at_load <name> <config edit> <expected message>
stops_at_load() {
  fixture && config "$2"
  autopilot
  same "$1: exit" "$code" 2
  expect "$1" "$out" "$3"
  same "$1: no agent started" "$(calls)" 0
}

# Undecided: no key at all.
fixture && config 'c.pop("sandbox", None)'
autopilot
same "undecided: exit" "$code" 2
expect "undecided" "$out" "This project hasn't decided whether the autopilot runs sandboxed."
expect "undecided: how" "$out" 'Run `/autopilot 001-export` to choose, or set "sandbox" in .claude/autopilot/config.json.'
same "undecided: no worktree" "$([ -e "$work" ] && echo made)" ""
same "undecided: no agent started" "$(calls)" 0

stops_at_load "not a boolean" 'c["sandbox"] = "yes"' "sandbox: must be true or false"
stops_at_load "no network" 'c["sandbox"] = True; c.pop("network", None)' "config: 'network' is missing"
stops_at_load "network not a list" 'c["sandbox"] = True; c["network"] = "pypi.org"' \
  "network: must be a list of strings"
stops_at_load "empty domain" 'c["sandbox"] = True; c["network"] = [""]' \
  "network: every entry must be a non-empty string"
stops_at_load "writable not a list" 'c["sandbox"] = True; c["network"] = []; c["writable"] = "~/.npm"' \
  "writable: must be a list of strings"

# Off: network isn't read, and the run goes on past config.
fixture && config 'c["sandbox"] = False; c.pop("network", None)'
autopilot
expect "off: past config" "$out" "Logs:"

finish
