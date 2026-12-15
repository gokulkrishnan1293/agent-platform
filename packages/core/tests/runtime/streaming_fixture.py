"""Runs one agent step offline with a capturing publish; shared by the streaming tests."""

import asyncio
from typing import Any

import httpx

from platform_core.config import Settings
from platform_core.definitions.agents import AgentDefinition
from platform_core.models import OktaTokenSource
from platform_core.registry import Deadline, ToolContext, ToolRegistry
from platform_core.runtime import Runner
from platform_core.storage import LocalObjectStore


def agent(model: dict[str, Any]) -> AgentDefinition:
    return AgentDefinition.model_validate(
        dict(
            name="test",
            version="draft",
            model={"name": "base", **model},
            input_schema={},
            output_schema={},
            steps=[
                dict(
                    id="answer",
                    type="agent",
                    skill=dict(name="demo", version=1),
                    output_schema={
                        "type": "object",
                        "required": ["answer", "note"],
                        "properties": {"answer": {"type": "string"}, "note": {"type": "string"}},
                    },
                )
            ],
        )
    )


def run_step(tmp_path, model: dict[str, Any], streaming: bool = True, inputs: Any = None):
    """The step's output, its events and the delta payloads it published."""
    definition = agent(model)
    settings = Settings(_env_file=None, llm_mode="fake", model_streaming=streaming)
    ctx = ToolContext("run_test", LocalObjectStore(tmp_path), Deadline.after(5))
    events: list[tuple[str, dict[str, Any]]] = []
    payloads: list[str] = []

    def emit(kind, data, *args):
        events.append((kind, data))
        return str(len(events))

    with httpx.Client() as client:
        runner = Runner(
            definition,
            {"answer": dict(body="Solve", sha256="a" * 64)},
            ToolRegistry(),
            ctx,
            settings,
            OktaTokenSource(settings, client),
            emit,
            publish=payloads.append,
        )
        args = inputs or {"answer": "forty-two", "note": "a long note " * 40}
        output = asyncio.run(runner.execute(definition.steps[0], args, None))
    return output, events, payloads
