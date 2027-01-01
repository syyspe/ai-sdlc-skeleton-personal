---
brief: meta/brief/before-shots.md
branch: meta-before-shots
date: 2027-01-01
---

# The proof keeps its "before" shots, or says why it has none — Plan

## Affected files

- `.claude/autopilot/config.py` — `e2e_files`: optional, checked like
  `test_files`, and the same as `test_files` when missing. Its docstring.
- `.claude/autopilot/before.py` — `branch_tests` matches by `e2e_files`, for
  changed and for deleted files. Its docstrings.
- `.claude/autopilot/web_proof.py` — `e2e_run` returns a problem when the
  report shows that no test could start.
- `.claude/autopilot/pytest_proof.py` — recognises such a JUnit report.
- `.claude/autopilot/README.md` — the key's row in Configuration, and the Proof
  row of the gates table.
- `.claude/autopilot/tests/proof.test.sh`, `proof-django.test.sh`,
  `session.test.sh` — the tests below.
- `.claude/skills/bootstrap/SKILL.md` — Step 4b: `stdout: 'pipe'` in the
  `webServer` block. Step 8: set `e2e_files`.
- `plugin/skills/onboard/fill.md` — set `e2e_files`.
- `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md` — version 3.7.0, in Ship.

## Work order

1. `Choose the files for the old code`: add `e2e_files` to `config.py` and use
   it in `before.py`, with the README's two rows — test: in `proof.test.sh`,
   with `"e2e_files": ["e2e/*"]` and a branch that adds and deletes both a unit
   test and a file in `e2e/`, the old code gets only the `e2e/` changes. In
   `session.test.sh`, a missing key is valid, and an empty list, a string and
   a non-string pattern are refused. The present tests, which don't set the key,
   show the default.
2. `Say when Playwright couldn't start`: in `e2e_run`, a report with `errors`
   and no tests gives the problem `` `<command>` exited <code> before it ran
   any test: `` and the last 2000 characters of its output — test: in
   `proof.test.sh`, such a report on call 3 passes the proof, puts the message
   and the output on the page, and marks no screen new. On call 2 it fails the
   proof with the same message.
3. `Say when pytest couldn't start`: the same problem when the JUnit report has
   an `error` and no case with a `classname`, which is how pytest reports a
   file it couldn't import — test: in `proof-django.test.sh`, the same two
   cases.
4. `Set it up in new projects`: the bootstrap and onboarding instructions —
   test: none: instructions only.
   - Bootstrap's `webServer` bullet gets `stdout: 'pipe'`, and why: Playwright
     drops the server's stdout by default, and `tsc` prints its errors there.
   - Bootstrap's `config.json` list gets `e2e_files`: with end-to-end tests,
     add `"e2e_files": ["e2e/*"]`. Without them, leave the key out.
   - Onboarding's list gets the same, with the patterns of the folders that
     hold the repo's browser tests and their helpers, only if the `E2E:` line
     was kept.

## Assumptions

- An empty `e2e_files` is refused, as for `test_files` — it would mean no before
  shots of new tests, and `before_after: false` already turns them off.
- `e2e_files` needn't be part of `test_files` — a project can then also name a
  file such as `playwright.config.ts`, if its new tests need the new one.
- `errors` beside tests that did run is left as it is — those tests have
  results, and the brief keeps what passes and fails unchanged.
- The message shows the command's output and not the report's `errors` —
  Playwright's own error says only "Exit code: 2", and the cause is in the
  output.
- The key isn't in the shipped `config.json` — see the brief's Approach. A test
  that sets it adds the line with `set_config`.
- Version 3.7.0, a minor — a new capability that copies across cleanly.

## Tests

- New: the cases named in steps 1–3.
- Updated: none.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done` — no output.

## Docs

None — `meta/docs/` describes nothing this changes. The autopilot's README is
part of step 1.

## Proof

Items 1 and 2 replay speed's stream `003-zero-when-still`, where the problem
was found, in a temporary clone: the code before it (`e957c7b`) with this
branch's autopilot, then 003's change (`9d8d464`) on top. They need the network,
for `npm ci`. Both were run on 2027-01-01 and showed what is described. Both
use port 4173, so run one at a time. Run them from the skeleton's root, after
defining:

```sh
replay() { # <sed script for config.json>
  skeleton=$PWD; d=$(mktemp -d)
  git clone -q /projects/speed "$d" && cd "$d" && git checkout -q -B old e957c7b &&
  git checkout -q 46f1e0d -- .claude &&
  cp "$skeleton"/.claude/autopilot/*.py .claude/autopilot/ &&
  sed -i "$1" .claude/autopilot/config.json &&
  sed -i "s/^  webServer: {/&\n    stdout: 'pipe',/" playwright.config.ts &&
  git add -A && git commit -qm tooling && git update-ref refs/remotes/origin/HEAD HEAD &&
  git checkout -q 9d8d464 -- src e2e brief plans && git commit -qm change &&
  npm ci --silent && python3 .claude/autopilot/proof.py 003-zero-when-still
  page=.autopilot/proof/003-zero-when-still.html
}
```

1. `(replay 's|"before_after": true,|&\n  "e2e_files": ["e2e/*"],|'; grep -o
   'alt="[^"]*, before"' $page)` — `alt="… · chromium, before"` lines: the old
   screens are on the page.
2. `(replay ''; grep -m1 -A15 '>Before<' $page | cut -c1-300)` — that the E2E
   command exited before it ran any test, and `tsc`'s error about
   `./standstill`. For pytest: step 3's tests, whose report is copied from a
   real run.
3. `grep -n "e2e_files\|stdout: 'pipe'" .claude/skills/bootstrap/SKILL.md
   plugin/skills/onboard/fill.md` — bootstrap has both, onboarding the first.
