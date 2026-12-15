import asyncio

import httpx
import pytest
from langchain_core.messages import AIMessage

from platform_core.config import Settings
from platform_core.definitions.agents import AgentDefinition
from platform_core.models import OktaTokenSource
from platform_core.models.fake_stream import FakeStreamingChat
from platform_core.registry import Deadline, ToolContext, ToolRegistry
from platform_core.runtime import Runner, StepFailure
from platform_core.storage import LocalObjectStore


def response(args, name="submit_output"):
    return AIMessage(
        content="x" * 2200,
        tool_calls=[dict(name=name, args=args, id="call")],
        additional_kwargs={"reasoning_content": "hidden"},
        response_metadata={"cost_usd": 0.01},
        usage_metadata=dict(input_tokens=12, output_tokens=8, total_tokens=20),
    )


@pytest.fixture
def invoke(monkeypatch, tmp_path):
    def run(replies, events, **limits):
        agent = AgentDefinition.model_validate(
            dict(
                name="test",
                version="draft",
                model={"name": "base"},
                input_schema={},
                output_schema={},
                steps=[
                    dict(
                        id="answer",
                        type="agent",
                        skill=dict(name="demo", version=1),
                        limits=limits,
                        model={"name": "step"},
                        output_schema={"type": "object", "required": ["answer"]},
                    )
                ],
            )
        )
        settings = Settings(_env_file=None, llm_mode="fake")
        ctx = ToolContext(None, LocalObjectStore(tmp_path), Deadline.after(5))

        def emit(kind, data, *args):
            events.append((kind, data))
            return str(len(events))

        queue = iter(replies)
        monkeypatch.setattr(
            "platform_core.runtime.loop.make_chat_model", lambda *_: FakeStreamingChat(message=next(queue))
        )
        with httpx.Client() as client:
            runner = Runner(
                agent,
                {"answer": dict(body="Solve", sha256="a" * 64)},
                ToolRegistry(),
                ctx,
                settings,
                OktaTokenSource(settings, client),
                emit,
            )
            return asyncio.run(runner.execute(agent.steps[0], {}, None))

    return run


def test_invalid_submission_is_returned_to_model(invoke):
    events = []
    assert invoke([response({}), response({"answer": 42})], events) == {"answer": 42}
    assert [d["passed"] for k, d in events if k == "validation"] == [False, True]
    calls = [d for k, d in events if k == "model_call"]
    assert calls[1]["context"]["tool_results"] > 0 and calls[1]["context"]["history"] > 0
    assert calls[0]["model"] == "step" and calls[0]["tokens_out"] == 8
    assert calls[0]["cost_usd"] == 0.01 and len(calls[0]["decision_summary"]) == 2000
    assert calls[0]["reasoning_summary"] == "hidden" and calls[0]["reasoning"] == "hidden"


@pytest.mark.parametrize(
    ("limits", "name", "code"),
    [
        ({"max_turns": 1}, "submit_output", "limit_exceeded"),
        ({"max_invalid_outputs": 1}, "submit_output", "invalid_output"),
        ({"max_tokens": 10}, "submit_output", "limit_exceeded"),
        ({"max_tool_calls": 0}, "other", "limit_exceeded"),
        ({}, "other", "tool_not_allowed"),
    ],
)
def test_limits_and_allowlist(invoke, limits, name, code):
    with pytest.raises(StepFailure) as exc:
        invoke([response({}, name)], [], **limits)
    assert exc.value.code == code and exc.value.step_id == "answer"
