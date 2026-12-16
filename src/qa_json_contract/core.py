"""Consumer-driven JSON response contract matcher."""

from __future__ import annotations

import re


def _type_name(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def match_value(value, expectation, path="$", violations=None):
    violations = violations if violations is not None else []
    if not isinstance(expectation, dict):
        if value != expectation:
            violations.append(
                {"path": path, "issue": "value-mismatch", "expected": expectation, "actual": value}
            )
        return violations
    if "type" in expectation:
        expected_type = expectation["type"]
        actual_type = expected_type
        if expected_type == "integer":
            actual_type = (
                "integer"
                if isinstance(value, int) and not isinstance(value, bool)
                else _type_name(value)
            )
            if actual_type != "integer":
                violations.append(
                    {
                        "path": path,
                        "issue": "type-mismatch",
                        "expected": "integer",
                        "actual": _type_name(value),
                    }
                )
                return violations
        elif _type_name(value) != expected_type:
            violations.append(
                {
                    "path": path,
                    "issue": "type-mismatch",
                    "expected": expected_type,
                    "actual": _type_name(value),
                }
            )
            return violations
    if "enum" in expectation and value not in expectation["enum"]:
        violations.append(
            {
                "path": path,
                "issue": "enum-mismatch",
                "expected": expectation["enum"],
                "actual": value,
            }
        )
    if (
        "pattern" in expectation
        and isinstance(value, str)
        and not re.search(expectation["pattern"], value)
    ):
        violations.append(
            {
                "path": path,
                "issue": "pattern-mismatch",
                "expected": expectation["pattern"],
                "actual": value,
            }
        )
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "min" in expectation and value < expectation["min"]:
            violations.append(
                {
                    "path": path,
                    "issue": "below-min",
                    "expected": expectation["min"],
                    "actual": value,
                }
            )
        if "max" in expectation and value > expectation["max"]:
            violations.append(
                {
                    "path": path,
                    "issue": "above-max",
                    "expected": expectation["max"],
                    "actual": value,
                }
            )
    if (
        isinstance(value, str)
        and "minLength" in expectation
        and len(value) < expectation["minLength"]
    ):
        violations.append(
            {"path": path, "issue": "too-short", "expected_min_length": expectation["minLength"]}
        )
    if isinstance(value, dict):
        fields = expectation.get("fields", {})
        for key in expectation.get("required", []):
            if key not in value:
                violations.append({"path": f"{path}.{key}", "issue": "missing-required"})
        for key, sub in fields.items():
            if key in value:
                match_value(value[key], sub, path=f"{path}.{key}", violations=violations)
    if isinstance(value, list) and "items" in expectation:
        for i, item in enumerate(value):
            match_value(item, expectation["items"], path=f"{path}[{i}]", violations=violations)
    return violations


def check_contract(response, contract):
    violations = match_value(response, contract)
    return {"ok": not violations, "violations": violations}
