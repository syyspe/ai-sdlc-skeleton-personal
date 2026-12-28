---
slug: private-ports
branch: meta-private-ports
date: 2026-12-28
---

# Tests that start servers don't run out of ports under WSL

## Problem

With WSL's mirrored networking, Linux gets only about 300 ephemeral ports.
Tests that start servers fill them with TIME-WAIT sockets, and a random few
then fail with `EADDRINUSE`. It looks like a bug in the branch, and costs a
rerun and a wait each time.

One project made from the skeleton, job-app, solved it with a small script that
runs the tests in a network namespace of their own (its stream
`071-test-port-exhaustion`, merged 2026-12-28). Any project with such tests on
the same kind of machine will meet the problem, and today would have to solve
it again.

## What done looks like

1. The skeleton ships the script and its test, and every project made from it
   gets them.
2. A session whose tests fail this way is pointed at the script by the
   instructions it is already reading.
3. A project that doesn't need the script is not changed by it.

## Approach

Copy job-app's two files unchanged. They name no project, language or test
tool. A project uses the script by putting it in front of its test command.

Rejected: having bootstrap put it in every project's test command. Most
projects start no servers in their tests, and it cuts the tests off from the
network, which some need.

**Downstream cost:** none beyond copying. Using the script is the project's
choice.

**`skeleton_only`:** nothing. The script is for the projects.

## Out of scope

- Raising WSL's port range, or changing its networking mode.
- Taking the new version into job-app. That is its own `/skeleton-update`.

## Open questions

None.
