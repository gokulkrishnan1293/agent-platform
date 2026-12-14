"""A step's inputs: references must resolve; a tool step's inputs must match the tool's input schema."""

from typing import Any

from jsonschema import Draft202012Validator

from platform_core.authoring.validation.problem import Problem, error
from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.scope import Scope, is_reference
from platform_core.authoring.validation.type_fit import misfit


def input_problems(
    step: str, inputs: dict[str, Any], scope: Scope, target: SchemaView | None = None, owner: str = "the tool"
) -> list[Problem]:
    """Check each input; with `target` (the input schema of `owner`) also names, required fields and types."""
    problems = []
    for name, value in inputs.items():
        where = f"inputs.{name}"
        expected = target.field(name) if target is not None else SchemaView.of({})
        if expected is None:
            problems.append(error("unknown_input", f"{owner} has no input {name}", step, where))
            continue
        if is_reference(value):
            resolved = scope.resolve(value)
            reason = resolved if isinstance(resolved, str) else misfit(resolved, expected)
            if reason:
                code = "bad_reference" if isinstance(resolved, str) else "type_mismatch"
                problems.append(error(code, f"{value}: {reason}", step, where))
        elif target is not None:
            problems += _literal_problems(step, where, value, expected)
    if target is not None:
        required = target.resolved().schema.get("required", [])
        problems += [
            error("missing_input", f"{owner} needs input {name}", step, f"inputs.{name}")
            for name in required
            if name not in inputs
        ]
    return problems


def _literal_problems(step: str, where: str, value: Any, expected: SchemaView) -> list[Problem]:
    schema = {**expected.schema, "$defs": expected.root.get("$defs", {})}
    messages = [e.message for e in Draft202012Validator(schema).iter_errors(value)]
    return [error("bad_literal", message, step, where) for message in messages[:3]]
