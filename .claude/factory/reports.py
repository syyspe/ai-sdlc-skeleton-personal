"""What each agent has to return: JSON schemas for --json-schema."""


def report(**properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


DONE_OR_BLOCKED = report(
    status={"enum": ["done", "blocked"]},
    reason={"type": "string", "description": "Why it is blocked; empty when done"},
)
FINDINGS = {"type": "array", "items": {"type": "string"}}
SCHEMAS = {
    "factory-plan": DONE_OR_BLOCKED,
    "factory-build": DONE_OR_BLOCKED,
    "factory-plan-check": report(
        verdict={"enum": ["PASS", "FAIL"]},
        findings=FINDINGS,
    ),
    "verifier": report(
        verdict={"enum": ["PASS", "PASS WITH CONCERNS", "FAIL"]},
        findings=FINDINGS,
    ),
    "factory-review": report(important=FINDINGS, nits=FINDINGS),
}
