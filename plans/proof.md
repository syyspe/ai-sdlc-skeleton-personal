# Proof of work: plan and streams

A factory run ends in a PR that nobody has watched being built. This adds
proof: what the change looks like when it runs. For a web UI that means
screenshots, for a CLI the commands and their output, collected into one HTML
page per stream. It also brings end-to-end tests into the process where a
project has a UI, since the screenshots come from them.

Work on the skeleton itself, so there's no brief and no slug: each stream is a
branch and a PR. **Next: stream 6.** A stream's PR ticks its own box under
"Streams" and corrects anything here it proved wrong. Stream 6 deletes this
file, so repos made from the template don't inherit it.

## Design

### The plan says what proves the change

The plan gets a `## Proof` section, written in Stage 2 next to Tests and Docs.
It lists one entry per item of the brief's "What done looks like", numbered
as the brief's items, so the page can pair them:

- **CLI:** a command and what to look for in its output, such as
  `` `./notes add "x" && ./notes list` — the new note is listed ``.
- **Web:** `` e2e `<test name>` `` and what its screenshots show, such as
  `` e2e `saves the theme` — the saved banner over the form ``. The name is
  the test's title, or its describe path joined with ` › `.
- `None — <why>` for a change with nothing to show, such as a refactor.

The plan gates require the section (or `None`), and that each entry gives a
command in backticks or says `None`. The plan check judges whether the
entries cover "What done looks like". The build may not change the section,
like the Work order: a rework could otherwise make a failing proof pass by
weakening its command.

### The runner collects it, no agent does

Following "the runner decides, the agents work": `proof.py` runs on the
finished build, before verify and review in each round (stream 1 moved it
there from after review: it costs no agent, so a failure shouldn't wait for
two). All three judge the same commit, so the page still shows the reviewed
one. It doesn't trust an agent's screenshots. It runs
things itself, in the worktree, on the reviewed commit:

- **CLI:** each command from the Proof section through `sh -c`, with a
  5-minute timeout. It records stdout, stderr and the exit code. Then it puts
  the worktree back as committed (`git reset --hard`, `git clean -d`), since
  a command like `./notes add` writes files. What a command writes outside
  the repo, such as under `$HOME`, stays, and a later run sees it.
- **Web:** the `E2E:` command from `CLAUDE.md`, once for all `e2e` entries,
  with Playwright's JSON reporter added. Stream 3 adds it through
  `PW_TEST_REPORTER=json` and `PLAYWRIGHT_JSON_OUTPUT_FILE` (exported before
  the command), not `--reporter`: the variable adds a reporter beside the
  config's instead of replacing it, and the `E2E:` line needn't be a bare
  `playwright test`. It's undocumented (present in 1.62–1.64); if a
  Playwright drops it, the run writes no report and proof says so. It takes the named tests' screenshot attachments and their pass or
  fail result. A test attaches each one explicitly (`testInfo.attach`) under a
  stable screen name, such as `settings-page` or `settings-page-saved`, rather
  than relying on `screenshot: 'on'`. Each one is taken right after reaching
  the screen, before any assertion about new behaviour. Both rules keep the
  before/after of stream 5 possible without changing stream 3's tests.

It writes `proof.html`: one section per entry, with the brief item, the command
or test, and its output or screenshots. The page is a single file with images
inlined as data URIs, so it can be opened, mailed or attached as it is.

**Gate:** every entry produced something. A command that exits non-zero, or a
named test that's missing, failed or has no screenshot, fails the gate. That
goes back to the build session, like a verify failure, within `rework_rounds`.

**Interactive use:** `python3 .claude/factory/proof.py <slug>` works on its own
too, so Stage 4 Ship can produce the same page by hand. It refuses a dirty
tree, because it resets the tree afterwards, and writes only the latest copy.

### Where the page goes

Decided: `.factory/runs/<slug>/<timestamp>/proof.html` (gitignored, like the
other logs, since command output can hold secrets), plus a copy at
`.factory/proof/<slug>.html` that's always the latest. The PR body gets a
`## Proof` section: the entries and their pass or fail result as text, and
where the page is on disk. Images don't go into git or the PR.

### End-to-end tests in the process

- **Bootstrap**, for UI stacks (Next.js, React + Node, Django, a UI-rendering
  Other): after scaffolding, ask whether to add Playwright. If yes:
  `npm init playwright@latest -- --quiet --browser=chromium --lang=ts`, or
  `npm i -D @playwright/test && npx playwright install chromium`. Django uses
  `pip install pytest-playwright && .venv/bin/playwright install chromium`.
  Check the OS libraries with `npx playwright install --dry-run` and a launch.
  When they're missing, give the user `! sudo npx playwright install-deps`,
  because bootstrap doesn't install system packages (same boundary as the
  Node runtime). Record the verified Playwright version.
- **`CLAUDE.md`:** an optional `E2E:` line under Commands. The single Test
  command stays the gate. E2E runs in verify and proof, since it's slower and
  needs a server (Playwright's `webServer` config starts one, with
  `reuseExistingServer: false`, so it never tests another checkout's server).
- **Factory build gates** (stream 2 found this): with `E2E:` set, every red
  and green gate runs `Test && E2E`. Otherwise a step whose test is an e2e
  test can't go red, since Test alone passes. Each step pays for an E2E run.
  The build may not change the `E2E:` line, like Test and Lint.
- **Factory config:** `setup` gains `&& npx playwright install chromium` (fast
  when it's already cached). Add `e2e/*` and `*/e2e/*` to `test_files`.
- **Stage 2 (`2-plan.md`, plan template):** when `E2E:` is set and a step
  changes what a user sees or does in the UI, that step's `test:` is an e2e
  test. The `Proof` section's rules go here as well.
- **Stage 4 / verifier:** run `E2E:` when it's set, alongside Test.
- **Bootstrap for a CLI:** no Playwright. Proof is CLI-type.

## Streams

- [x] **1. Proof for CLIs.** `proof.py` (Proof section parser, command runner,
  HTML writer), the plan section and its gate, the run.py wiring (after
  verify, before docs), the PR body section, and tests in
  `.claude/factory/tests/`.
- [x] **2. E2E in the process.** Bootstrap's Playwright step, the `E2E:`
  command line, `test_files` patterns, the `2-plan.md` and template rules,
  verifier and Stage 4 running E2E.
- [x] **3. Proof for web.** `web_proof.py` runs `E2E:` with the JSON
  reporter and inlines each named test's image attachments into the page.
  The plan gate refuses an `e2e` entry when `CLAUDE.md` has no `E2E:`.
  Decided: web proof covers Playwright Test only. A Django project's UI
  items are command entries that run the pytest test (output, no
  screenshots); bootstrap says so. Tested with a fake `E2E:` that writes a
  report, and by hand against Playwright 1.64.1.
- [x] **4. Trial and close.** Runs on 2026-12-15, all on Sonnet: CLI briefs
  005-search and 006-edit in `/projects/tests/factory-live/app`, and web
  brief 001-counter-reset in a new private repo, `syyspe/factory-trial-web`
  (React + Vite + Vitest + Playwright 1.66.0), at
  `/projects/tests/factory-live/web`. All three ended in a draft PR, at
  0.71 to 0.89 USD. What they showed, and fixed here:
  - The planner wrote CLI proof commands as assertions (`out=$(…) && [
    "$out" = … ]`), which pass in silence: the page showed "(nothing)". The
    plan check's wording asked for that ("exits 0 only when the item
    works"). Now a command lets the program's output through, an expected
    failure ends `; echo "exit $?"`, and a command that prints nothing fails
    the proof gate. 006-edit, run after the fix, shows real output.
  - A web plan gave the test for a brief item its own step, after the code
    that makes it pass, so it could never go red and the build stopped
    blocked. `2-plan.md` and the plan check now say such a test is one more
    test of the step that makes it pass. The rerun did that and passed.
  - A fresh web project fails preflight: Playwright exits 1 with no tests,
    and bootstrap deleted the example. Now bootstrap writes a smoke test of
    the app's home page (the admin login page for Django) and keeps it
    until the first UI plan replaces it. `--pass-with-no-tests` was tried
    and dropped: a wrong `testDir` would pass too.
  Not fixed: bootstrap's Vite scaffold has no unit test runner, so it gets
  no Test command (the trial added Vitest by hand); and `gh repo create
  --push` leaves origin's HEAD unset, which preflight reports clearly.
- [x] **5. Before and after, for web.** `before.py`: when the named e2e
  tests pass, proof runs them again in a temporary worktree at the branch's
  merge-base with `DEFAULT`, with the branch's test files (by `test_files`)
  checked out on top and `setup` run first. Shots pair by caption (screen
  name and project), side by side; a screen the old code didn't reach is
  marked new, on the page and with "(new)" in the PR. A failure there gates
  nothing; the page notes its first lines, without the call log. No before
  run when an after test failed. `"before_after"` in `config.json`, optional
  and on by default. Trialled by hand on 2026-12-15 on
  factory-trial-web's 001-counter-reset, in a scratch worktree with the new
  code committed on top: 18 s for both runs, exit 0. The reload test showed
  the point: "Count is 0" before, "Count is 3" after; the after-reset
  screen came out new (no Reset button on the old code).
- [ ] **6. Screenshots for Django.** A Django project's UI items are command
  entries today: pytest output, no screenshots. Give them shots as a record
  of what the UI change did, with no screenshot code in the tests. Proposed:
  Django entries become `e2e` entries; `proof.py` runs the `E2E:` command
  (`.venv/bin/pytest e2e`) with `PYTEST_ADDOPTS` adding pytest-playwright's
  `--screenshot=on --output=<dir>` and `--junitxml=<file>`, so the command
  isn't changed, as stream 3 does with `PW_TEST_REPORTER`. Pass or fail
  comes from the JUnit report; each named test's shot is its
  `test-finished-*.png`, which pytest-playwright takes at the end of the
  test, passed or failed. `before.py` then works for Django unchanged, apart
  from reading this report. Limits: one shot per test, of its last screen,
  not named screens along the way; and it's a record, not a check. To
  settle: how an entry names a pytest test (node id, or `-k` name), the
  slugified folder names pytest-playwright writes, and the `2-plan.md`,
  plan gate and bootstrap wording that now says Django gets no
  screenshots. Verify against a real Django project with pytest-playwright
  (a venv in a scratch project; needs the network). Then document it, and
  delete this file.

## Decisions

Made 2026-12-15:

1. The page stays local, under `.factory/`.
2. A failed proof stops the run after the rework rounds, like a failed verify.
3. Before/after screenshots come in stream 5, as fresh shots taken on the
   stream's start commit. Stream 3's naming and timing rules prepare for it.

## This machine's Playwright (not repo work)

Findings from 2026-12-15:

- **What's here is the standard layout.** Playwright is meant to be a
  per-project dev dependency (`@playwright/test` pinned in `package.json`),
  not a global install. Its browsers are Playwright's own builds, pinned per
  Playwright version, and `npx playwright install` puts them in the shared
  cache `~/.cache/ms-playwright` (overridable with `PLAYWRIGHT_BROWSERS_PATH`).
  System browsers aren't used, except Chrome via `channel: 'chrome'`.
- **Why there are three of each:** `~/.cache/ms-playwright/.links` records
  three projects, each pinning a different version. Playwright deletes a
  browser revision on its next install once no linked project needs it, so
  nothing here is orphaned yet. It's about 3.5 GB.
  - `/projects/mooc/nextjs/blogs`: 1.62.1
  - `/projects/tests/gwt/e2e`: 1.63.0
  - `/projects/nextpath-course/workout-app`: 1.64.1
  - Latest on npm: 1.66.0
- **To bring it up to date**, project by project, in the ones still in use:
  `npm i -D @playwright/test@latest && npx playwright install`. For a project
  that's finished, delete its `node_modules` instead. The next `playwright
  install` anywhere then removes the revisions nobody needs. `npx playwright
  uninstall --all` clears the cache completely; projects reinstall on demand.
- The OS libraries (libnss3, libgbm1, libasound2) are present. `sudo npx
  playwright install-deps` fills in any that a newer version needs.
- No global `playwright` and no system browser are needed. The factory and
  bootstrap use the project's own version through `npx`.
