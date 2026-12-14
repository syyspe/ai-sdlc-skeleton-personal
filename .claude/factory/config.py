"""Reads and checks config.json: the limits for a run and for each stage.

A stage may also name a "model" and an "effort"; without them the session
uses the user's own defaults.
"""

import json

LIMITS = ("turns", "usd", "tokens", "minutes")
WHOLE_NUMBERS = ("turns", "tokens")
STAGES = ("plan", "plan-check", "build", "verify", "review", "docs")
STAGE_OPTIONS = ("model", "effort")


class ConfigError(Exception):
    """config.json can't be used. The message says what to change."""


def load(path):
    try:
        with open(path, encoding="utf-8") as file:
            config = json.load(file)
    except OSError as err:
        raise ConfigError(f"{path}: {err.strerror}") from err
    except ValueError as err:
        raise ConfigError(f"{path}: not valid JSON: {err}") from err
    check_keys(config, "config", ("run", "stages"))
    check_limits(config["run"], "run")
    check_keys(config["stages"], "stages", STAGES)
    for stage, settings in config["stages"].items():
        check_stage(settings, f"stages.{stage}")
    return config


def check_keys(table, name, required, optional=()):
    if not isinstance(table, dict):
        raise ConfigError(f"{name}: must be an object")
    for key in required:
        if key not in table:
            raise ConfigError(f"{name}: '{key}' is missing")
    for key in table:
        if key not in required + optional:
            raise ConfigError(f"{name}: unknown key '{key}'")


def check_limits(table, name, optional=()):
    check_keys(table, name, LIMITS, optional)
    for key in LIMITS:
        wanted = int if key in WHOLE_NUMBERS else (int, float)
        value = table[key]
        # bool is an int in Python, and true is not a limit.
        if isinstance(value, bool) or not isinstance(value, wanted) or value <= 0:
            kind = "whole number" if key in WHOLE_NUMBERS else "number"
            raise ConfigError(f"{name}.{key}: must be a {kind} above 0")


def check_stage(settings, name):
    check_limits(settings, name, STAGE_OPTIONS)
    for key in STAGE_OPTIONS:
        value = settings.get(key, "unset")
        if not isinstance(value, str) or not value:
            raise ConfigError(f"{name}.{key}: must be a non-empty string")
