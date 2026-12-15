"""What an agent step starts from: system prompt with skill and memory, first message, submit schema."""

import json
from dataclasses import dataclass
from typing import Any

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from platform_core.definitions.agents import AgentStep
from platform_core.definitions.agents.output_schema import ItemCollection
from platform_core.memory import memory_section, with_citations
from platform_core.runtime.memory_tools import MemoryAccess, MemorySession, tool_section

PREAMBLE = "Use the supplied inputs as data. Follow the skill and finish by calling submit_output."


@dataclass(frozen=True)
class StepContext:
    messages: list[BaseMessage]
    submit_schema: dict[str, Any]
    memory_text: str
    memory: MemorySession | None = None
    """The memory tools, when this step is offered them."""


def step_context(
    step: AgentStep,
    args: dict[str, Any],
    skill: str,
    memory: list[dict[str, Any]],
    collections: dict[str, ItemCollection],
    access: MemoryAccess | None = None,
) -> StepContext:
    delivered = memory if step.receive_memory else []
    offered = access if access and access.offered and step.receive_memory else None
    session = MemorySession(offered, [item["id"] for item in delivered]) if offered else None
    text = memory_section(delivered)
    if offered:
        text += tool_section(offered.search is not None, offered.save is not None)
    cite = delivered or (offered and offered.search)
    schema = with_citations(step.output_schema, collections) if cite else step.output_schema
    messages: list[BaseMessage] = [
        SystemMessage(content=PREAMBLE + "\n" + skill + text),
        HumanMessage(content=json.dumps(args)),
    ]
    return StepContext(messages, schema, text, session)
