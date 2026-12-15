"""Checks on reasoning settings (docs/03-agents.md#reasoning).

The platform doesn't know which provider is behind a model id, so what only some providers
refuse is a warning.
"""

from typing import Any

from pydantic import ValidationError

from platform_core.authoring.validation.problem import Problem, error, warning
from platform_core.definitions.agents import AgentStep, Step
from platform_core.definitions.common import ModelSettings, effective_model

REPLACED = ("reasoning_effort", "thinking")


def reasoning_problems(definition: dict[str, Any], steps: list[Step | None]) -> list[Problem]:
    try:
        base = ModelSettings.model_validate(definition.get("model") or {})
    except ValidationError:
        return []  # reported by the shape check
    problems = _params(base, None)
    agent_steps = [s for s in steps if isinstance(s, AgentStep)]
    if not agent_steps:
        problems += _settings(base, None)
    for step in agent_steps:
        problems += _params(step.model, step.id) + _settings(effective_model(base, step.model), step.id)
    return problems


def _params(model: ModelSettings | None, step: str | None) -> list[Problem]:
    params = (model.params if model else None) or {}
    return [
        error("reasoning_in_params", f"params.{key}: use reasoning instead", step, f"model.params.{key}")
        for key in REPLACED
        if key in params
    ]


def _settings(model: ModelSettings, step: str | None) -> list[Problem]:
    reasoning = model.reasoning
    if reasoning is None:
        return []
    problems = []
    budget, limit = reasoning.budget_tokens, model.max_tokens
    if budget is not None and limit is not None and budget >= limit:
        message = f"reasoning budget {budget} must be less than max tokens {limit}"
        problems.append(error("reasoning_budget", message, step, "model.reasoning.budget_tokens"))
    if model.temperature is not None:
        message = "some providers refuse temperature with reasoning; leave it unset"
        problems.append(warning("reasoning_temperature", message, step, "model.temperature"))
    if "tool_choice" in (model.params or {}):
        message = "some providers refuse a forced tool_choice with reasoning"
        problems.append(warning("reasoning_tool_choice", message, step, "model.params.tool_choice"))
    return problems
