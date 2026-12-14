"""The workflow's output: required with several last steps, and it must fit `output_schema`."""

from typing import Any

from platform_core.authoring.validation import Problem, SchemaView, error
from platform_core.authoring.validation.scope import Scope
from platform_core.authoring.validation.type_fit import misfit


def output_problems(definition: dict[str, Any], scope: Scope, last: list[str]) -> list[Problem]:
    """`scope` sees every step; `last` are the steps the workflow ends with."""
    if not last:
        return []
    schema = definition.get("output_schema")
    target = SchemaView.of(schema if isinstance(schema, dict) else {})
    output = definition.get("output")
    if output is None:
        if len(last) == 1:
            return _fit(scope, f"$steps.{last[0]}", target, "output")
        message = f"steps {', '.join(last)} all end the workflow; map the output from them"
        return [error("output_required", message, None, "output")]
    if isinstance(output, str):
        return _fit(scope, output, target, "output")
    if not isinstance(output, dict):
        return []
    problems = []
    for key, ref in output.items():
        field = target.field(key)
        if field is None:
            problems.append(
                error("unknown_output", f"output_schema has no field {key}", None, f"output.{key}")
            )
        else:
            problems += _fit(scope, ref, field, f"output.{key}")
    required = target.resolved().schema.get("required") or []
    missing = [name for name in required if name not in output]
    return problems + [
        error("missing_output", f"output_schema requires {n}", None, f"output.{n}") for n in missing
    ]


def _fit(scope: Scope, ref: Any, target: SchemaView, where: str) -> list[Problem]:
    if not isinstance(ref, str):
        return []
    resolved = scope.resolve(ref)
    if isinstance(resolved, str):
        return [error("bad_reference", f"{ref}: {resolved}", None, where)]
    reason = misfit(resolved, target)
    return [error("type_mismatch", f"{ref}: {reason}", None, where)] if reason else []
