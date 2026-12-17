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

# --- the fixture: a skeleton at 1.0.0
skel="$tmp/skeleton"
mkdir -p "$skel" && cd "$skel" || exit 1
git init -q .
mkdir -p .claude/hooks .claude/skills/bootstrap .claude/skills/sdlc meta brief .github/workflows
printf '# Project\n\n## Commands\n\n- Test: <test command>\n' >CLAUDE.md
printf '{\n  "hooks": {\n    "PreToolUse": [\n      {"matcher": "Bash", "hooks": [{"type": "command", "command": "guard.sh"}]}\n    ],\n    "SessionStart": [\n      {"hooks": [{"type": "command", "command": "start.sh"}]}\n    ]\n  }\n}\n' >.claude/settings.json
echo 'echo hook' >.claude/hooks/guard.sh && chmod +x .claude/hooks/guard.sh
echo "bootstrap" >.claude/skills/bootstrap/SKILL.md
echo "sdlc" >.claude/skills/sdlc/SKILL.md
printf '{\n  "version": "1.0.0",\n  "source": "%s",\n  "skeleton_only": ["meta/"],\n  "project_owned": ["CLAUDE.md", ".gitignore"]\n}\n' "$skel" >.claude/skeleton.json
echo "meta" >meta/x.md
echo "template" >brief/TEMPLATE.md
for f in LICENSE SECURITY.md README.md REVIEW.md .github/dependabot.yml .github/workflows/claude-review.yml; do
  echo "skeleton $f" >"$f"
done
printf '.venv/\n__pycache__/\n' >.gitignore
git add -A && git commit -q -m skeleton && git tag -a v1.0.0 -m "Skeleton 1.0.0"

export SKELETON_ONBOARD_SOURCE="$skel" SKELETON_ONBOARD_VERSION=1.0.0

# brownfield <name>: a new repo with one commit, its own origin, and cd into it.
brownfield() {
  mkdir -p "$tmp/$1" && cd "$tmp/$1" || exit 1
  git init -q . && git remote add origin "https://github.com/someone/$1.git"
  echo "code" >main.py
  git add -A && git commit -q -m code
}
commit_all() { git add -A && git commit -q -m "$1"; }
run() { python3 "$ONBOARD" "$@" 2>&1; }

# --- check
cd "$tmp" && mkdir plain && cd plain || exit 1
out=$(run check); code=$?
expect "check: not a git repo" "$out" "not a git repository"
expect "check: not a git repo stops" "$code" "2"

brownfield bare
out=$(run check); code=$?
expect "check: a bare repo passes" "$code" "0"
expect "check: names the version" "$out" "Skeleton 1.0.0"
expect "check: no signals" "$out" "Process signals: none"
expect "check: no clashes" "$out" "Clashes: none"
expect "check: lists the default declines" "$out" "LICENSE"
expect "check: fetches the tag apart from the project's" \
  "$(git for-each-ref --format='%(refname)' refs/skeleton/)" "refs/skeleton/v1.0.0"
lacks "check: writes nothing" "$(git status --porcelain)" "?"

echo "more" >>main.py
out=$(run check); code=$?
expect "check: uncommitted changes" "$out" "uncommitted changes"
expect "check: uncommitted changes stop" "$code" "2"
git checkout -q main.py

mkdir .claude && echo '{}' >.claude/skeleton.json && commit_all marker
out=$(run check); code=$?
expect "check: already on the skeleton" "$out" "/skeleton-update"
expect "check: already on the skeleton stops" "$code" "2"

brownfield itself && git remote set-url origin "$skel"
out=$(run check); code=$?
expect "check: the skeleton itself" "$out" "the skeleton itself"
expect "check: the skeleton itself stops" "$code" "2"

brownfield untagged
out=$(SKELETON_ONBOARD_VERSION=9.9.9 run check); code=$?
expect "check: no such tag" "$out" "v9.9.9"
expect "check: no such tag stops" "$code" "1"

brownfield processed
mkdir -p docs/adr .github/ISSUE_TEMPLATE
echo "how we work" >CONTRIBUTING.md
echo "agents" >AGENTS.md
echo "decision" >docs/adr/0001.md
echo "bug" >.github/ISSUE_TEMPLATE/bug.md
commit_all process
out=$(run check)
expect "check: CONTRIBUTING.md" "$out" "- CONTRIBUTING.md"
expect "check: AGENTS.md" "$out" "- AGENTS.md"
expect "check: an adr folder" "$out" "- docs/adr/"
expect "check: a docs folder" "$out" "- docs/"
expect "check: issue templates" "$out" "- .github/ISSUE_TEMPLATE/"

brownfield clashing
mkdir .claude && echo "# Ours" >CLAUDE.md && echo '{"permissions": {}}' >.claude/settings.json
commit_all ours
out=$(run check)
expect "check: a CLAUDE.md clash" "$out" "- CLAUDE.md"
expect "check: a settings.json clash" "$out" "- .claude/settings.json"
expect "check: CLAUDE.md is a signal too" "$out" "Process signals:"

# --- install
brownfield installing
out=$(run install); code=$?
expect "install: done" "$code" "0"
expect "install: says how many" "$out" "Installed 7 files."
expect "install: CLAUDE.md as the tag has it" "$(git show refs/skeleton/v1.0.0:CLAUDE.md | diff - CLAUDE.md 2>&1 && echo same)" "same"
expect "install: a hook" "$(cat .claude/hooks/guard.sh 2>&1)" "echo hook"
[ -x .claude/hooks/guard.sh ] && pass=$((pass + 1)) ||
  { fail=$((fail + 1)); echo "FAIL: install: hooks stay executable"; }
expect "install: stages what it wrote" "$(git diff --cached --name-only)" "brief/TEMPLATE.md"
for path in meta .claude/skills/bootstrap LICENSE SECURITY.md README.md .github .claude/skeleton.json; do
  [ ! -e "$path" ] && pass=$((pass + 1)) ||
    { fail=$((fail + 1)); echo "FAIL: install: wrote $path"; }
done

cd "$tmp/clashing" || exit 1
out=$(run install)
expect "install: leaves a clash alone" "$(cat CLAUDE.md)" "# Ours"
expect "install: lists the clash" "$out" "- CLAUDE.md"
expect "install: writes the rest" "$(cat .claude/skills/sdlc/SKILL.md 2>&1)" "sdlc"
git reset -q --hard && git clean -qfd

brownfield in-the-way
echo "a file" >brief && commit_all "brief as a file"
out=$(run install)
expect "install: a file where a folder goes" "$out" "- brief/TEMPLATE.md"
expect "install: the file stays" "$(cat brief)" "a file"

brownfield dirty-install && echo "more" >>main.py
out=$(run install); code=$?
expect "install: refuses uncommitted changes" "$code" "2"
[ ! -e CLAUDE.md ] && pass=$((pass + 1)) ||
  { fail=$((fail + 1)); echo "FAIL: install: wrote despite refusing"; }

# --- merge-settings and merge-gitignore
brownfield merging
mkdir .claude
printf '{\n  "permissions": {"allow": ["Bash(ls)"]},\n  "hooks": {\n    "PreToolUse": [\n      {"matcher": "Bash", "hooks": [{"type": "command", "command": "mine.sh"}]}\n    ]\n  }\n}\n' >.claude/settings.json
printf 'node_modules/\n.venv/\n' >.gitignore
commit_all ours
run install >/dev/null
out=$(run merge-settings); code=$?
expect "merge-settings: done" "$code" "0"
settings=$(cat .claude/settings.json)
expect "merge-settings: keeps the permissions" "$settings" '"Bash(ls)"'
expect "merge-settings: keeps the project's hook" "$settings" '"mine.sh"'
expect "merge-settings: adds a hook beside it" "$settings" '"guard.sh"'
expect "merge-settings: adds an event" "$settings" '"start.sh"'
expect "merge-settings: stages it" "$(git diff --cached --name-only)" ".claude/settings.json"
run merge-settings >/dev/null
count=$(grep -o 'guard.sh' .claude/settings.json | wc -l)
expect "merge-settings: twice adds nothing" "$count" "1"
bash_groups=$(python3 -c 'import json; print(len(json.load(open(".claude/settings.json"))["hooks"]["PreToolUse"]))')
expect "merge-settings: one group per matcher" "$bash_groups" "1"

out=$(run merge-gitignore); code=$?
expect "merge-gitignore: done" "$code" "0"
expect "merge-gitignore: keeps the project's lines" "$(cat .gitignore)" "node_modules/
.venv/"
expect "merge-gitignore: adds the missing line" "$(cat .gitignore)" "__pycache__/"
run merge-gitignore >/dev/null
expect "merge-gitignore: twice adds nothing" "$(grep -c '__pycache__/' .gitignore)" "1"
expect "merge-gitignore: one .venv line" "$(grep -c '^.venv/$' .gitignore)" "1"

cd "$tmp/installing" || exit 1
out=$(run merge-gitignore)
expect "merge-gitignore: nothing to add to the skeleton's own" "$(cat .gitignore)" ".venv/
__pycache__/"

brownfield bad-json
mkdir .claude && echo '{"hooks": {},}' >.claude/settings.json && commit_all "bad json"
run install >/dev/null
out=$(run merge-settings); code=$?
expect "merge-settings: invalid JSON is named" "$out" ".claude/settings.json isn't valid JSON"
expect "merge-settings: invalid JSON stops" "$code" "2"
lacks "merge-settings: no traceback" "$out" "Traceback"

# --- marker
cd "$tmp/merging" || exit 1
git checkout -q refs/skeleton/v1.0.0 -- .github/workflows/claude-review.yml
out=$(run marker --owned .claude/settings.json --declined REVIEW.md); code=$?
expect "marker: done" "$code" "0"
field_list() {
  python3 -c 'import json,sys; print(" ".join(json.load(open(".claude/skeleton.json")).get(sys.argv[1], [])))' "$1"
}
expect "marker: the tag's version" "$(field .claude/skeleton.json version 2>&1)" "1.0.0"
expect "marker: the tag's source" "$(field .claude/skeleton.json source 2>&1)" "$skel"
expect "marker: the tag's skeleton_only" "$(field_list skeleton_only 2>&1)" "meta/"
owned=$(field_list project_owned 2>&1)
expect "marker: the tag's project_owned" "$owned" "CLAUDE.md"
expect "marker: plus what the project kept merged" "$owned" ".claude/settings.json"
declined=$(field_list declined 2>&1)
expect "marker: default declines" "$declined" "LICENSE"
expect "marker: bootstrap declined" "$declined" ".claude/skills/bootstrap/"
expect "marker: plus what the project kept as its own" "$declined" "REVIEW.md"
lacks "marker: a default taken is not declined" "$declined" "claude-review.yml"
expect "marker: .bootstrapped" "$(cat .claude/.bootstrapped 2>&1)" "skeleton: 1.0.0"
expect "marker: stages both" "$(git diff --cached --name-only)" ".claude/.bootstrapped"
commit_all onboarded
out=$(python3 "$REPO/.claude/skills/skeleton-update/update.py" status 2>&1)
expect "marker: skeleton-update reads it" "$out" "Skeleton 1.0.0: up to date."
expect "marker: then check refuses" "$(run check)" "/skeleton-update"

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
