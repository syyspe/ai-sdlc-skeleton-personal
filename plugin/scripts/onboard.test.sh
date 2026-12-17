#!/usr/bin/env bash
# Tests for onboard.py, the onboard skill's script. Builds a throwaway
# skeleton with a tagged version, and brownfield repos beside it that the
# onboard runs in.
#
# Run: bash plugin/scripts/onboard.test.sh

set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ONBOARD="$HERE/onboard.py"
REPO="$(cd "$HERE/../.." && pwd)"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export GIT_CONFIG_GLOBAL="$tmp/gitconfig" GIT_CONFIG_SYSTEM=/dev/null
git config --file "$GIT_CONFIG_GLOBAL" user.email t@example.com
git config --file "$GIT_CONFIG_GLOBAL" user.name t
git config --file "$GIT_CONFIG_GLOBAL" init.defaultBranch master

pass=0
fail=0

# expect <name> <text> <expected substring>
expect() {
  if [[ "$2" == *"$3"* ]]; then
    pass=$((pass + 1))
  else
    fail=$((fail + 1))
    printf 'FAIL: %s\n      wanted: %s\n      got:\n%s\n' "$1" "$3" "$2"
  fi
}

# lacks <name> <text> <unwanted substring>
lacks() {
  if [[ "$2" != *"$3"* ]]; then
    pass=$((pass + 1))
  else
    fail=$((fail + 1))
    printf 'FAIL: %s\n      did not want: %s\n      got:\n%s\n' "$1" "$3" "$2"
  fi
}

field() {  # field <json file> <key>
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$1" "$2"
}

# --- the plugin follows the skeleton's version and source
expect "plugin: version is the skeleton's" \
  "$(field "$REPO/plugin/.claude-plugin/plugin.json" version 2>&1)" \
  "$(field "$REPO/.claude/skeleton.json" version)"
expect "plugin: repository is the skeleton's source" \
  "$(field "$REPO/plugin/.claude-plugin/plugin.json" repository 2>&1)" \
  "$(field "$REPO/.claude/skeleton.json" source)"
expect "marketplace: lists the plugin" \
  "$(cat "$REPO/.claude-plugin/marketplace.json" 2>&1)" '"source": "./plugin"'
skeleton_only=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["skeleton_only"])' \
  "$REPO/.claude/skeleton.json")
expect "skeleton_only: the plugin" "$skeleton_only" "'plugin/'"
expect "skeleton_only: the marketplace" "$skeleton_only" "'.claude-plugin/'"

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
