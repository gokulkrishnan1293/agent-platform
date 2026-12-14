"""Shape checks: a draft against its definition contract (agent or application), errors placed on steps."""

from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from pydantic import BaseModel, TypeAdapter, ValidationError

from platform_core.authoring.validation.problem import Problem, error
from platform_core.definitions.agents import AgentDefinition, AgentStep, Step

_STEP: TypeAdapter[Step] = TypeAdapter(Step)


def step_label(raw: Any, index: int) -> str:
    """The step's id, or `#<n>` when it has no usable id."""
    step_id = raw.get("id") if isinstance(raw, dict) else None
    return step_id if isinstance(step_id, str) and step_id else f"#{index + 1}"


def shape_problems(definition: dict[str, Any], model: type[BaseModel] = AgentDefinition) -> list[Problem]:
    try:
        model.model_validate(definition)
    except ValidationError as invalid:
        return [_problem(definition, e) for e in invalid.errors()]
    return []


def _problem(definition: dict[str, Any], e: Any) -> Problem:
    loc = list(e["loc"])
    if loc == ["steps"] and e["type"] == "too_short":
        return error("no_steps", "Add at least one step.")
    if len(loc) >= 2 and loc[0] == "steps" and isinstance(loc[1], int):
        raw = (definition.get("steps") or [None] * (loc[1] + 1))[loc[1]]
        rest = loc[2:]
        if rest and isinstance(raw, dict) and rest[0] == raw.get("type"):
            rest = rest[1:]  # the discriminator tag pydantic adds
        return error("invalid", e["msg"], step_label(raw, loc[1]), _path(rest))
    return error("invalid", e["msg"], None, _path(loc))


def _path(loc: list[Any]) -> str | None:
    return ".".join(str(part) for part in loc) or None


def parse_steps(definition: dict[str, Any], adapter: TypeAdapter[Any] = _STEP) -> list[Any]:
    """Each step parsed on its own, so one broken step doesn't hide problems in the others."""
    raw_steps = definition.get("steps")
    if not isinstance(raw_steps, list):
        return []
    parsed: list[Any] = []
    for raw in raw_steps:
        try:
            parsed.append(adapter.validate_python(raw))
        except ValidationError:
            parsed.append(None)
    return parsed


def schema_problems(definition: dict[str, Any], steps: list[Step | None]) -> list[Problem]:
    """Embedded JSON Schemas must themselves be valid JSON Schema."""
    found: list[tuple[str | None, str, Any]]
    found = [(None, name, definition.get(name)) for name in ("input_schema", "output_schema")]
    found += [(s.id, "output_schema", s.output_schema) for s in steps if isinstance(s, AgentStep)]
    problems = []
    for step, field, schema in found:
        if not isinstance(schema, dict):
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as bad:
            problems.append(error("invalid_schema", f"not a valid JSON Schema: {bad.message}", step, field))
    return problems
