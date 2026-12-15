"""A stand-in for the litellm module behind ChatLiteLLM: records requests, returns canned replies."""

from typing import Any

import litellm
from litellm import ModelResponseStream

TOOL = {
    "type": "function",
    "function": {"name": "submit_output", "description": "d", "parameters": {"type": "object"}},
}


def stream_chunks() -> list[ModelResponseStream]:
    def chunk(delta: dict[str, Any], **extra: Any) -> ModelResponseStream:
        return ModelResponseStream(choices=[{"index": 0, "delta": delta, **extra}])

    call = {
        "index": 0,
        "id": "c1",
        "type": "function",
        "function": {"name": "submit_output", "arguments": '{"a"'},
    }
    return [
        chunk({"role": "assistant", "reasoning_content": "think "}),
        chunk({"reasoning_content": "hard"}),
        chunk({"content": "Checking"}),
        chunk({"tool_calls": [call]}),
        chunk({"tool_calls": [{"index": 0, "function": {"arguments": ": 1}"}}]}),
        ModelResponseStream(
            choices=[{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
            usage={
                "prompt_tokens": 10,
                "completion_tokens": 7,
                "completion_tokens_details": {"reasoning_tokens": 4},
            },
        ),
    ]


def signed_reply(turn: int) -> litellm.ModelResponse:
    message = {
        "role": "assistant",
        "content": "Checking.",
        "tool_calls": [
            {"id": f"c{turn}", "type": "function", "function": {"name": "submit_output", "arguments": "{}"}}
        ],
        "thinking_blocks": [{"type": "thinking", "thinking": f"think {turn}", "signature": f"sig{turn}"}],
        "reasoning_content": f"think {turn}",
    }
    return litellm.ModelResponse(
        model="claude",
        choices=[{"index": 0, "finish_reason": "tool_calls", "message": message}],
        usage={"prompt_tokens": 10, "completion_tokens": 5},
    )


class FakeLiteLLM:
    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []

    async def acompletion(self, **request: Any) -> Any:
        self.requests.append(request)
        if request.get("stream"):

            async def chunks():
                for chunk in stream_chunks():
                    yield chunk

            return chunks()
        return signed_reply(len(self.requests))
