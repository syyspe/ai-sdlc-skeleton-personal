"""What each agent has to return: JSON schemas for --json-schema."""


def report(**properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


SCHEMAS = {
    "factory-plan": report(
        status={"enum": ["done", "blocked"]},
        reason={"type": "string", "description": "Why it is blocked; empty when done"},
    ),
    "factory-plan-check": report(
        verdict={"enum": ["PASS", "FAIL"]},
        findings={"type": "array", "items": {"type": "string"}},
    ),
}
