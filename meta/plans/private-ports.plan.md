---
brief: meta/brief/private-ports.md
branch: meta-private-ports
date: 2026-12-28
---

# Tests that start servers don't run out of ports under WSL — Plan

## Affected files

- `.claude/scripts/private-net.sh` — new. Runs the command it is given in a
  network namespace of its own, or directly where that isn't possible.
- `.claude/scripts/tests/private-net.test.sh` — new. Its test.
- `.claude/skills/sdlc/stages/4-ship.md` — "When a step fails" names the
  symptom and the script.
- `README.md` — a row for `.claude/scripts/` in the table of parts.
- `.claude/skeleton.json`, `plugin/.claude-plugin/plugin.json`,
  `meta/CHANGELOG.md` — version 3.6.0, in Ship.

## Work order

1. `Private network script`: add `.claude/scripts/private-net.sh`, the same
   bytes as job-app's at `b6e0a3e` — test:
   `.claude/scripts/tests/private-net.test.sh`, also job-app's.
2. `Point at the script`: add to "When a step fails" in `4-ship.md`:

   > A random few tests failing with `EADDRINUSE`, different ones each run, is
   > usually not the branch: under WSL's mirrored networking Linux has only
   > about 300 ephemeral ports, and tests that start servers use them up. Put
   > `sh .claude/scripts/private-net.sh` in front of the test command, in
   > `CLAUDE.md` or in the script it calls. The tests then have their own
   > ports, and no network but loopback.

   And the README row — test: none: instructions only.

## Assumptions

- The pointer goes in Stage 4 only — that is where the full suite runs and
  where the failure cost time. `CLAUDE.md` would load it in every session of
  every project, most of which never need it.
- Both files are copied byte for byte — job-app then already has what the
  update ships.
- The script stays opt-in — see the brief's Approach.
- The autopilot needs no change. Tried on 2026-12-28 with `srt`: its sandbox
  already has its own network, with ports 32768–60999. The script can't make
  another one there, says so on stderr, and runs the command.
- Version 3.6.0, a minor — a new capability that copies across cleanly.
  `README.md` is project-owned, but the row merges by itself, or can be
  dropped.

## Tests

- New: `.claude/scripts/tests/private-net.test.sh` — arguments and exit code
  come through; the command sees only loopback; without `unshare` the command
  still runs and the script says so.
- Verification command: `for t in $(git ls-files '*.test.sh'); do bash "$t"
  >/dev/null || echo "FAILED: $t"; done` — no output.

## Docs

None — `meta/docs/` describes nothing this changes.

## Proof

1. `sh .claude/scripts/private-net.sh cat /proc/sys/net/ipv4/ip_local_port_range`
   — `32768 60999`, where the same `cat` without the script gives WSL's small
   range.
2. `grep -n "private-net" .claude/skills/sdlc/stages/4-ship.md README.md` —
   both name it.
3. `git diff --stat v3.5.1 -- CLAUDE.md .claude/skills/bootstrap` — nothing.
