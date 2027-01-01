---
slug: before-shots
branch: meta-before-shots
date: 2027-01-01
---

# The proof keeps its "before" shots, or says why it has none

## Problem

The proof page shows each screen beside the same screen on the old code. For
that, `.claude/autopilot/before.py` copies every test file the branch changed
onto the old code and runs the E2E command there. Found in the project speed
(its stream `004-proof-before-shots`, which waits for this):

- **The shots go missing.** The branch's unit tests are copied too. A unit test
  of a new source file imports a file the old code doesn't have. If the E2E
  command builds the app first and the build type-checks the tests, the build
  fails and no browser test runs. Any project built like that loses its before
  shots each time a branch adds a source file with a unit test.
- **The page gives the wrong reason.** It says "the run on the old code has no
  test of that name" for every test, even one that existed before. Playwright
  still writes its report when its web server can't start, with no tests in it
  and the reason under `errors`, which the runner ignores.

pytest has the second problem too. When one test file can't be imported, it
runs none, and its report holds only the import error. Both were reproduced on
2027-01-01, with Playwright 1.66.1 and current pytest.

## What done looks like

1. A project can name the files its browser tests need, in a new optional key
   in `config.json`, `e2e_files`. Only those are copied onto, or deleted from,
   the old code. Without the key, nothing changes.
2. When an E2E run couldn't start its tests, the page says so and shows the
   error, for Playwright and for pytest, on the old code and in the proof's own
   run.
3. Bootstrap and the plugin's onboarding set `e2e_files` in a project that has
   browser tests. Bootstrap's Playwright config also passes on the web server's
   stdout, which Playwright drops by default and where `tsc` prints its errors.

## Approach

`e2e_files` holds patterns like those of `test_files`, and defaults to them.

Rejected:

- Working the files out from the test report. It names the test files, but not
  the helpers they import.
- Changing the default to `e2e/*`. A project that keeps its browser tests
  elsewhere would lose its before shots without a word.

**Downstream cost:** none beyond copying. `config.json` is project-owned, and
the shipped one doesn't get the key, so there is nothing to merge. A project
with browser tests gains from setting the key, which the changelog's Then line
says.

**`skeleton_only`:** nothing new.

## Out of scope

- What passes or fails the proof.
- A browser test that itself imports a new source file. It still can't load on
  the old code, but the page now says so.
- Taking the new version into speed. Its own stream does that.

## Open questions

None.
