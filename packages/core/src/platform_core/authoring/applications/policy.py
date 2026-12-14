"""A feedback policy must fit the pinned agent version: its collections, producer steps and mapper exist."""

from typing import Any

from platform_core.authoring.validation import DraftCatalog
from platform_core.definitions.agents import item_collections
from platform_core.definitions.feedback import FeedbackPolicy


def policy_problems(
    policy: FeedbackPolicy, agent: dict[str, Any], catalog: DraftCatalog
) -> list[tuple[str, str]]:
    """`(path inside the policy, message)` for each reason the policy doesn't fit the agent version."""
    collections = item_collections(agent.get("output_schema") or {})
    steps = {step.get("id") for step in agent.get("steps") or [] if isinstance(step, dict)}
    problems = []
    for name, spec in policy.collections.items():
        if name not in collections:
            problems.append((f"collections.{name}", f"the agent has no collection {name}"))
        elif spec.producer_step and spec.producer_step not in steps:
            message = f"the agent has no step {spec.producer_step}"
            problems.append((f"collections.{name}.producer_step", message))
    mapper = policy.mapper
    if mapper is not None and catalog.tool(mapper.name, mapper.version) is None:
        problems.append(("mapper", f"no tool {mapper.name}@{mapper.version}"))
    return problems
