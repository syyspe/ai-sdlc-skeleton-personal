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
    found, problem = e2e_run(command, cwd)
    for entry in entries:
        if problem:
            entry.problem = problem
        else:
            show(entry, found)


def e2e_run(command, cwd):
    """(titles, spec) for each test of one run of the E2E command, and why
    there are none if it wrote no report."""
    with tempfile.TemporaryDirectory() as folder:
        report = Path(folder) / "report.json"
        line = REPORTER.format(report=shlex.quote(str(report)), command=command)
        exit_code, output = run_command(line, cwd)
        if not report.exists():
            return [], (
                f"`{command}` exited {exit_code} and wrote no Playwright report. "
                f"Web proof needs Playwright Test.\n{output[-2000:]}"
            )
        return list(every_spec(json.loads(report.read_text(encoding="utf-8")))), ""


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
    matching = named(entry.test, found)
    if not matching:
        entry.problem = "the E2E run has no test of that name"
        return
    shots, errors = attached(matching)
    entry.shots += shots
    if not all(spec["ok"] for spec in matching):
        entry.problem = "it failed:\n" + errors
    elif not entry.shots:
        entry.problem = 'it attached no screenshot: use testInfo.attach("<screen name>", ...)'


def named(test, found):
    return [spec for titles, spec in found if test in (titles[-1], " › ".join(titles))]


def attached(specs):
    """The specs' screenshots, as (caption, data URI), and their errors."""
    shots, errors = [], []
    for project, result in last_tries(specs):
        images = [item for item in result["attachments"] if is_image(item)]
        shots += [(caption(item["name"], project), data_uri(item)) for item in images]
        errors += [error.get("message", "") for error in result["errors"]]
    return shots, COLOURS.sub("", "\n".join(errors)).strip()


def last_tries(specs):
    """(project, its last try), for each project a spec's test ran in."""
    for spec in specs:
        for test in spec["tests"]:
            yield from ((test["projectName"], result) for result in test["results"][-1:])


def is_image(attachment):
    return attachment["contentType"].startswith("image/")


def caption(name, project):
    return f"{name} · {project}" if project else name


def data_uri(attachment):
    if "body" in attachment:
        body = attachment["body"]
    else:
        body = base64.b64encode(Path(attachment["path"]).read_bytes()).decode()
    return f"data:{attachment['contentType']};base64,{body}"
