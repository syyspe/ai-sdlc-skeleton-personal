"""Proof for a web UI: the screenshots that the plan's e2e tests attach.

The runner runs the project's E2E command once, with Playwright's JSON
reporter added beside the ones its config names, and takes each named test's
result and its image attachments from the report. A test attaches a screen
with `testInfo.attach("<screen name>", ...)`.
"""

import base64
import json
import re
import shlex
import tempfile
from pathlib import Path

from shell import run_command

# Undocumented, but unlike --reporter it adds a reporter rather than
# replacing the config's, and it needs no change to the E2E command.
REPORTER = "export PW_TEST_REPORTER=json PLAYWRIGHT_JSON_OUTPUT_FILE={report}; {command}"
COLOURS = re.compile(r"\x1b\[[0-9;]*m")


def show_tests(entries, command, cwd):
    """Fills in each entry's screenshots, or its problem. Reads them before
    the caller puts the tree back, since a screenshot may be a file there."""
    if not command:
        for entry in entries:
            entry.problem = "CLAUDE.md has no E2E command to run it"
        return
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "report.json"
        line = REPORTER.format(report=shlex.quote(str(report)), command=command)
        exit_code, output = run_command(line, cwd)
        if not report.exists():
            problem = (
                f"`{command}` exited {exit_code} and wrote no Playwright report. "
                f"Web proof needs Playwright Test.\n{output[-2000:]}"
            )
            for entry in entries:
                entry.problem = problem
            return
        found = list(every_spec(json.loads(report.read_text(encoding="utf-8"))))
    for entry in entries:
        show(entry, found)


def every_spec(report):
    """(titles, spec) for each test in the report. The titles are its
    describe blocks' and its own, without the file's."""
    for suite in report["suites"]:
        yield from specs(suite, ())


def specs(suite, titles):
    for spec in suite.get("specs", []):
        yield titles + (spec["title"],), spec
    for child in suite.get("suites", []):
        yield from specs(child, titles + (child["title"],))


def show(entry, found):
    """A test is named by its title, or its titles joined with ` › ` as
    Playwright prints them."""
    matching = [spec for titles, spec in found if entry.test in (titles[-1], " › ".join(titles))]
    if not matching:
        entry.problem = "the E2E run has no test of that name"
        return
    results = []  # (project, its last try), for each project the test ran in
    for spec in matching:
        for test in spec["tests"]:
            results += [(test["projectName"], result) for result in test["results"][-1:]]
    errors = []
    for project, result in results:
        attached = result["attachments"]
        images = [item for item in attached if item["contentType"].startswith("image/")]
        entry.shots += [(caption(item["name"], project), data_uri(item)) for item in images]
        errors += [error.get("message", "") for error in result["errors"]]
    if not all(spec["ok"] for spec in matching):
        entry.problem = "it failed:\n" + COLOURS.sub("", "\n".join(errors)).strip()
    elif not entry.shots:
        entry.problem = 'it attached no screenshot: use testInfo.attach("<screen name>", ...)'


def caption(name, project):
    return f"{name} · {project}" if project else name


def data_uri(attachment):
    if "body" in attachment:
        body = attachment["body"]
    else:
        body = base64.b64encode(Path(attachment["path"]).read_bytes()).decode()
    return f"data:{attachment['contentType']};base64,{body}"
