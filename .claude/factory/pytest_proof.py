"""Proof for a UI tested with pytest-playwright, such as Django's: the
screenshot it takes of each test's last screen.

The runner adds `--screenshot=on`, `--output` and `--junitxml` through
PYTEST_ADDOPTS, so the E2E command stays as it is. pytest-playwright 0.10.0
and later write each shot's path into the JUnit report, as a
`playwright_screenshot` property of its test. A shot is taken at the end of
the test, passed or failed, so it's a record of where the test got to, not a
check: the test's assertions are the check.
"""

import base64
import shlex
import xml.etree.ElementTree as ElementTree
from pathlib import Path

SHOT = "playwright_screenshot"


def pytest_options(folder):
    """What PYTEST_ADDOPTS adds: a shot of every test, and the report."""
    shots = shlex.quote(str(folder / "shots"))
    report = shlex.quote(str(folder / "junit.xml"))
    return f"--screenshot=on --output={shots} --junitxml={report}"


def pytest_runs(report, cwd, names):
    """name -> (ok, shots, errors) for each named test the report has. Shot
    paths in it are relative to cwd, where pytest ran."""
    cases = list(ElementTree.parse(report).iter("testcase"))
    runs = {}
    for name in names:
        if matching := [case for case in cases if dotted(name) in case_names(case)]:
            runs[name] = results(matching, cwd)
    return runs


def dotted(name):
    """A test named by its node id, `e2e/test_theme.py::test_saves`, in the
    dotted form the JUnit report uses. A function name stays as it is."""
    return name.split("[")[0].replace(".py::", ".").replace("::", ".").replace("/", ".")


def case_names(case):
    """A test case answers to its function's name, and to its dotted node id."""
    function = case.get("name").split("[")[0]
    return function, f"{case.get('classname')}.{function}"


def results(cases, cwd):
    """All of the cases, which are one test in each browser or parameter."""
    ok, shots, errors = True, [], []
    for case in cases:
        problems = case.findall("failure") + case.findall("error")
        ok = ok and not problems
        errors += [problem.get("message", "") for problem in problems]
        shots += screenshots(case, cwd)
    return ok, shots, "\n".join(errors)


def screenshots(case, cwd):
    """(caption, data URI) for each page the test had open at its end. The
    caption is the same on the old code, passed or failed, so before and
    after pair."""
    params = case.get("name").partition("[")[2][:-1]
    paths = [item.get("value") for item in case.iter("property") if item.get("name") == SHOT]
    shots = enumerate(paths, 1)
    return [(caption(index, params), data_uri(Path(cwd) / path)) for index, path in shots]


def caption(index, params):
    screen = "last screen" if index == 1 else f"last screen {index}"
    return f"{screen} · {params}" if params else screen


def data_uri(path):
    return f"data:image/png;base64,{base64.b64encode(path.read_bytes()).decode()}"
