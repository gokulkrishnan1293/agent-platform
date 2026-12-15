"""A fake chat model that streams like ChatLiteLLM: reasoning, then text, then tool-call argument fragments.

LangChain's GenericFakeChatModel drops tool calls when it streams, so offline runs use this one.
"""

import json
import re
from collections.abc import Iterator
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult


def with_reasoning(message: AIMessage) -> AIMessage:
    """The reply with offline reasoning text, as a model asked to reason would give it."""
    names = ", ".join(call["name"] for call in message.tool_calls) or "an answer"
    text = f"Offline reasoning · the inputs and the results so far point to {names} next."
    kwargs = {**message.additional_kwargs, "reasoning_content": text}
    return message.model_copy(update={"additional_kwargs": kwargs})


def _words(text: str) -> list[str]:
    return [part for part in re.split(r"(\s)", text) if part]


class FakeStreamingChat(BaseChatModel):
    message: AIMessage

    @property
    def _llm_type(self) -> str:
        return "fake-streaming"

    def _generate(
        self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **kwargs: Any
    ) -> ChatResult:
        return ChatResult(generations=[ChatGeneration(message=self.message)])

    def _stream(
        self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **kwargs: Any
    ) -> Iterator[ChatGenerationChunk]:
        reasoning = str(self.message.additional_kwargs.get("reasoning_content") or "")
        chunks = [
            AIMessageChunk(content="", additional_kwargs={"reasoning_content": word})
            for word in _words(reasoning)
        ]
        chunks += [AIMessageChunk(content=word) for word in _words(self.message.text)]
        for index, call in enumerate(self.message.tool_calls):
            raw = json.dumps(call["args"])
            for start in range(0, max(len(raw), 1), 8):
                first = start == 0
                chunks.append(
                    AIMessageChunk(
                        content="",
                        tool_call_chunks=[
                            {
                                "name": call["name"] if first else None,
                                "args": raw[start : start + 8],
                                "id": call["id"] if first else None,
                                "index": index,
                                "type": "tool_call_chunk",
                            }
                        ],
                    )
                )
        rest = {
            k: v
            for k, v in self.message.additional_kwargs.items()
            if k not in ("reasoning_content", "tool_calls")
        }
        chunks.append(
            AIMessageChunk(
                content="",
                additional_kwargs=rest,
                response_metadata=self.message.response_metadata,
                usage_metadata=self.message.usage_metadata,
            )
        )
        for chunk in chunks:
            generation = ChatGenerationChunk(message=chunk)
            if run_manager:
                run_manager.on_llm_new_token(str(chunk.content), chunk=generation)
            yield generation
