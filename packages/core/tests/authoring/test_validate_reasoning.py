from typing import Any

from platform_core.authoring.validation import validate_draft

from .catalog_fake import FakeCatalog, reader


def _problems(definition: dict[str, Any]) -> set[tuple[Any, ...]]:
    return {(p.severity, p.code, p.step, p.field) for p in validate_draft(definition, FakeCatalog()).problems}


def _with_step_model(model: dict[str, Any], **agent: Any) -> dict[str, Any]:
    definition = reader(model={"name": "model-a", **agent})
    definition["steps"][1]["model"] = model
    return definition


def test_reasoning_with_effort_alone_is_fine() -> None:
    assert _problems(reader(model={"name": "model-a", "reasoning": {"effort": "medium"}})) == set()


def test_budget_must_be_below_max_tokens_after_the_step_merge() -> None:
    definition = _with_step_model({"reasoning": {"budget_tokens": 4000}}, max_tokens=4000)
    field = "model.reasoning.budget_tokens"
    assert ("error", "reasoning_budget", "read_pages", field) in _problems(definition)
    assert _problems(_with_step_model({"reasoning": {"budget_tokens": 4000}}, max_tokens=16000)) == set()


def test_reasoning_settings_in_params_are_errors_where_they_are_set() -> None:
    agent = reader(model={"name": "model-a", "params": {"reasoning_effort": "low"}})
    assert ("error", "reasoning_in_params", None, "model.params.reasoning_effort") in _problems(agent)
    step = _with_step_model({"params": {"thinking": {"type": "enabled"}}})
    assert ("error", "reasoning_in_params", "read_pages", "model.params.thinking") in _problems(step)


def test_temperature_and_tool_choice_with_reasoning_are_warnings() -> None:
    definition = _with_step_model({"temperature": 0, "params": {"tool_choice": "required"}})
    definition["model"]["reasoning"] = {"effort": "high"}
    found = _problems(definition)
    assert ("warning", "reasoning_temperature", "read_pages", "model.temperature") in found
    assert ("warning", "reasoning_tool_choice", "read_pages", "model.params.tool_choice") in found


def test_a_step_can_turn_the_agents_reasoning_off() -> None:
    definition = _with_step_model({"reasoning": None, "temperature": 0}, reasoning={"budget_tokens": 9000})
    definition["model"]["max_tokens"] = 2000
    assert _problems(definition) == set()
