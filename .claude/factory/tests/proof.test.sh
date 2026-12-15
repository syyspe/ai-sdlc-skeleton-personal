#!/usr/bin/env bash
# Tests for the proof: the plan's Proof section, its gate, the page and the
# PR's section, and proof.py by hand. No network, no cost.
#
# Run: bash .claude/factory/tests/proof.test.sh

set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/fixture.sh"

BUILT="plan|Red: export prints|Print it|Tidy up"
FIX="echo '# fixed' >>src/export.sh; git commit -qam 'Fix it' -m 'Step: 1'"
body() { cat "$(tail -1 "$fake/pr")"; }
page() { cat .factory/runs/001-export/*/proof.html; }
latest() { cat .factory/proof/001-export.html; }
dirt() { git -C "$work" status --porcelain; }

# proved <sed script>: a built stream whose plan's Proof section the script
# changed. Call 1 is the first after the proof.
proved() {
  planned
  by_hand "sed -i '$1' $P && git commit -qam 'plan proof'"
  by_hand "$RED; $GREEN; $PLAIN" && rm "$fake"/*
}
proof_is() { proved "/^## Proof/,\$d" && by_hand "printf '## Proof\n\n%s\n' '$1' >>$P && git commit -qam proof"; }

# --- A good build: the command's output is on the page and the PR says so.
proved "s/prints a,b/prints a,b <ok>/" && approves 1
factory
same "passes" "$code $(calls)" "0 2"
expect "the PR has a Proof section" "$(body)" '## Proof

1. `sh src/export.sh`: ran. Look for: prints a,b <ok>'
expect "and where the page is" "$(body)" "The page: $PWD/.factory/proof/001-export.html"
expect "the page has the brief's item" "$(page)" '<h2>1. `export` prints a &lt;slug&gt;.'
expect "the command" "$(page)" '<pre class="command">$ sh src/export.sh</pre>'
expect "its output" "$(page)" '<pre class="stdout">a,b
</pre>'
expect "what to look for, escaped" "$(page)" "prints a,b &lt;ok&gt;"
expect "and the commit" "$(page)" "Commit $(git -C "$work" rev-parse --short=10 HEAD)"
same "the latest copy is the same" "$(latest)" "$(page)"
expect "proof runs before the agents" "$(cat .factory/runs/001-export/*/run.md)" "proof: ok: the proof commands succeed"

# --- A command that fails goes back to the build session, before any agent.
proved "s|1. \`sh src/export.sh\`|1. \`grep -c fixed src/export.sh\`|"
agent 1 "$DONE" "$FIX" && echo simple-code >"$fake/1.skills" && approves 2
factory
same "a failed proof is reworked" "$code $(calls)" "0 3"
expect "the builder hears why" "$(cat "$fake/1.prompt")" "the runner ran the commands of $P's Proof section"
expect "with the exit code" "$(cat "$fake/1.prompt")" '1. `grep -c fixed src/export.sh` exited 1:'
same "its fix" "$(git -C "$work" log --reverse --format=%s main..HEAD | paste -sd '|')" "plan|plan proof|Red: export prints|Print it|Tidy up|Fix it"
expect "the page shows the passing run" "$(page)" '<pre class="stdout">1'

# --- One that never passes stops the run, with nothing spent on agents.
proved "s|1. \`sh src/export.sh\`|1. \`echo nope >\&2; exit 3\`|"
set_config 's/"rework_rounds": 2/"rework_rounds": 0/'
factory
same "stops" "$code $(calls)" "1 0"
expect "says why" "$out" "gate 'the proof commands succeed' still fails after 0 rounds"
expect "with its errors" "$out" "exited 3:
nope"
expect "the page shows the failure" "$(page)" "failed, exit 3"
expect "and the errors" "$(page)" '<pre class="stderr">nope'

# --- What the commands write is taken away again.
proved "s|1. \`sh src/export.sh\`|1. \`echo x >out.txt; echo >>src/export.sh; sh src/export.sh\`|"
approves 1
factory
same "a command that writes files" "$code $(calls)" "0 2"
same "leaves the tree as committed" "$(dirt)" ""

# --- Nothing to prove.
proof_is "None — a refactor, nothing to show" && approves 1
factory
same "a plan with nothing to prove" "$code $(calls)" "0 2"
expect "the PR says why" "$(body)" "## Proof

None — a refactor, nothing to show"
same "no page" "$(find .factory -name '*.html')" ""

proof_is '1. `sh src/export.sh` — a,b
2. None — the docs, which have no command' && approves 1
factory
same "an entry with nothing to run" "$code" 0
expect "is in the PR" "$(body)" "2. None — the docs, which have no command"
expect "and on the page" "$(page)" "nothing to run"

# --- The builder may not change the Proof section.
proved "s|1. \`sh src/export.sh\`|1. \`false\`|"
set_config 's/"gate_retries": 2/"gate_retries": 0/'
agent 1 "$DONE" "sed -i 's/\`false\`/\`true\`/' $P; $FIX" && echo simple-code >"$fake/1.skills"
factory
same "a weakened proof stops" "$code" 1
expect "says what" "$out" "$P: its Proof section"

# --- The plan's gates.
# plan_fails <name> <expected problem> <sed script for the plan>
plan_fails() {
  fixture && writes 1 "sed -i '$3' $P; git commit -qam x"
  set_config 's/"gate_retries": 2/"gate_retries": 0/'
  factory
  same "plan: $1 stops" "$code" 1
  expect "plan: $1" "$out" "$2"
}
plan_fails "no Proof section" "section 'Proof' is missing or empty" '/^## Proof/,$d'
plan_fails "no entries" "the Proof section has no numbered entries" 's/^1\. .sh src.export.sh. — prints a,b$/Run it./'
plan_fails "an entry without a command" "give no command in backticks, and don't say None:
1. sh src/export.sh — prints a,b" 's/`//g'
plan_fails "the template's text" "template text left" 's/^1\. .sh src.export.sh. — prints a,b$/1. `<a command that shows brief item 1 working>` — x/'

# --- By hand, for Stage 4.
by_hand_proof() { out=$(cd "$1" && python3 .claude/factory/proof.py "${2:-001-export}" 2>&1); code=$?; }
proved "s/prints a,b/a,b/"
by_hand_proof "$work"
same "by hand: passes" "$code" 0
expect "by hand: says what ran" "$out" '1. `sh src/export.sh`: ran. Look for: a,b'
expect "by hand: the page is in the main checkout" "$out" "The page: $PWD/.factory/proof/001-export.html"
expect "by hand: the page" "$(latest)" '<pre class="stdout">a,b'
echo x >>"$work/src/export.sh"
by_hand_proof "$work"
same "by hand: a dirty tree" "$code" 2
expect "by hand: says so" "$out" "commit or stash first"
by_hand "git checkout -q src/export.sh; echo exit 1 >>src/export.sh; git commit -qam broken"
by_hand_proof "$work"
same "by hand: a failure" "$code" 1
expect "by hand: names it" "$out" "failed, exit 1"
by_hand_proof "$work" 002-other
same "by hand: no plan" "$code" 2
expect "by hand: says so" "$out" "plans/002-other.plan.md isn't committed here"

finish
