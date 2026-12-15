"""ChatLiteLLM through the proxy route, with litellm faked: what reasoning and streaming give us."""

import asyncio
import json

import httpx
import pytest
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from platform_core.config import Settings
from platform_core.definitions.common import ModelSettings
from platform_core.models import OktaTokenSource, make_chat_model
from platform_core.models.factory import reasoning_options
from platform_core.runtime.callback import ModelTrace
from platform_core.runtime.streaming import call_model

from .litellm_fake import TOOL, FakeLiteLLM


def _chat(fake: FakeLiteLLM, **model):
    settings = Settings(_env_file=None, llm_mode="proxy", llm_base_url="http://proxy")
    with httpx.Client() as client:
        chat = make_chat_model(
            settings, OktaTokenSource(settings, client), ModelSettings(**model), [TOOL], []
        )
    chat.bound.client = fake
    return chat


def test_reasoning_maps_to_litellm_names():
    assert reasoning_options(None) == {}
    assert reasoning_options(ModelSettings(name="m", reasoning={"effort": "high"}).reasoning) == {
        "reasoning_effort": "high"
    }
    both = ModelSettings(name="m", reasoning={"effort": "low", "budget_tokens": 2048}).reasoning
    assert reasoning_options(both) == {"thinking": {"type": "enabled", "budget_tokens": 2048}}


def test_the_request_carries_reasoning_and_params_cannot_carry_thinking():
    fake = FakeLiteLLM()
    asyncio.run(_chat(fake, name="m", reasoning={"budget_tokens": 2048}).ainvoke([HumanMessage("hi")]))
    assert fake.requests[0]["thinking"] == {"type": "enabled", "budget_tokens": 2048}
    with pytest.raises(ValueError, match="thinking"):
        _chat(fake, name="m", params={"thinking": {"type": "enabled"}})


def test_a_streamed_call_gives_deltas_reasoning_tokens_and_the_tool_call():
    sent: list[str] = []
    trace = ModelTrace(model="m", context={"inputs": 1})
    chat = _chat(FakeLiteLLM(), name="m", reasoning={"effort": "low"})
    message = asyncio.run(
        call_model(chat, [HumanMessage("hi")], trace, stream=True, publish=sent.append, header={"turn": 1})
    )
    assert message.tool_calls[0]["args"] == {"a": 1}
    parts = [p for payload in sent for p in json.loads(payload)["parts"]]
    assert parts == [
        {"type": "reasoning", "text": "think hard"},
        {"type": "text", "text": "Checking"},
        {"type": "tool_args", "call": 0, "tool": "submit_output", "text": '{"a": 1}'},
    ]
    assert trace.data["reasoning_tokens"] == 4 and trace.data["tokens_out"] == 7
    assert trace.data["reasoning"] == "think hard"


def test_through_the_proxy_route_the_library_does_not_send_thinking_back():
    """langchain-litellm can't tell what is behind a gateway: it keeps no signed thinking for litellm_proxy/.

    If a library upgrade changes this, revisit docs/03-agents.md#reasoning and open question 23.
    """
    fake = FakeLiteLLM()
    messages = [SystemMessage("sys"), HumanMessage("{}")]
    first = asyncio.run(_chat(fake, name="claude-x", reasoning={"budget_tokens": 2048}).ainvoke(messages))
    assert first.additional_kwargs["reasoning_content"] == "think 1"
    assert "thinking_blocks" not in first.additional_kwargs
    messages += [first, ToolMessage(content="{}", tool_call_id="c1", name="submit_output")]
    asyncio.run(_chat(fake, name="claude-x", reasoning={"budget_tokens": 2048}).ainvoke(messages))
    assert all("thinking_blocks" not in m for m in fake.requests[1]["messages"])
