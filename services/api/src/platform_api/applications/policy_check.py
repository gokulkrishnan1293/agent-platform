"""A feedback policy must fit the pinned version: its collections, producer steps and mapper must exist."""

from typing import Any

from platform_api.errors import ApiError
from platform_core.definitions.agents import AgentDefinition, item_collections
from platform_core.definitions.feedback import FeedbackPolicy
from platform_core.registry import ToolRegistry


def _mapper_found(policy: FeedbackPolicy, registry: ToolRegistry) -> bool:
    ref = policy.mapper
    if ref is None:
        return True
    tools = [t for t in registry.all() if t.name == ref.name]
    return any(t.version == ref.version or t.major == ref.version for t in tools)


def check_policy(raw: dict[str, Any], definition: AgentDefinition, registry: ToolRegistry) -> None:
    """Raises `422 invalid_policy` with one problem per reason."""
    policy = FeedbackPolicy.model_validate(raw)
    collections = item_collections(definition.output_schema)
    steps = {step.id for step in definition.steps}
    problems = []
    for name, spec in policy.collections.items():
        if name not in collections:
            problems.append(dict(path=f"collections.{name}", message=f"the agent has no collection {name}"))
        elif spec.producer_step and spec.producer_step not in steps:
            message = f"the agent has no step {spec.producer_step}"
            problems.append(dict(path=f"collections.{name}.producer_step", message=message))
    if not _mapper_found(policy, registry):
        assert policy.mapper is not None
        message = f"no tool {policy.mapper.name}@{policy.mapper.version}"
        problems.append(dict(path="mapper", message=message))
    if problems:
        raise ApiError(422, "invalid_policy", problems[0]["message"], problems)
