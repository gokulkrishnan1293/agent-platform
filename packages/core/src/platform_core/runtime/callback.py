"""Capture visible model output and usage. No raw provider metadata enters the trace."""

import json
import time
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, LLMResult

from platform_core.runtime.reasoning_capture import estimate, reasoning_fields


def breakdown(messages: list[BaseMessage], preamble: str, skill: str, memory: str = "") -> dict[str, int]:
    history = results = 0
    for message in messages[2:]:
        if isinstance(message, ToolMessage):
            results += estimate(str(message.content))
        else:
            history += estimate(str(message.content))
            if isinstance(message, AIMessage):
                history += estimate(json.dumps(message.tool_calls))
                if message.additional_kwargs.get("thinking_blocks"):
                    history += estimate(json.dumps(message.additional_kwargs["thinking_blocks"]))
    return dict(
        preamble=estimate(preamble),
        skill=estimate(skill),
        memory=estimate(memory),
        inputs=estimate(str(messages[1].content)),
        history=history,
        tool_results=results,
    )


class ModelTrace(BaseCallbackHandler):
    run_inline = True
    raise_error = True

    def __init__(self, **data: Any):
        self.data = data
        self.start = time.monotonic()

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        generation = response.generations[0][0]
        if not isinstance(generation, ChatGeneration) or not isinstance(generation.message, AIMessage):
            return
        msg = generation.message
        usage = msg.usage_metadata
        reported = (response.llm_output or {}).get("token_usage") or {}
        text = msg.text
        reasoning = reasoning_fields(msg, reported)
        guess = estimate(text + json.dumps(msg.tool_calls)) + reasoning.get("reasoning_tokens", 0)
        self.data.update(
            tokens_in=usage["input_tokens"]
            if usage
            else reported.get("prompt_tokens", sum(self.data["context"].values())),
            tokens_out=usage["output_tokens"] if usage else reported.get("completion_tokens", guess),
            **reasoning,
            tool_calls_requested=[c["name"] for c in msg.tool_calls],
            decision_summary=text[:2000],
            duration_ms=int((time.monotonic() - self.start) * 1000),
        )
        for source in (msg.response_metadata, response.llm_output or {}, reported):
            for key in ("cost_usd", "response_cost", "cost"):
                if isinstance(source.get(key), (int, float)):
                    self.data["cost_usd"] = source[key]
                    return
