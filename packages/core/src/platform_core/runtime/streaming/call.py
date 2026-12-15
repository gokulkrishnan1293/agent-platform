"""One model call, streamed unless MODEL_STREAMING is off; the chunks add up to the same final message."""

from typing import Any

from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage, message_chunk_to_message
from langchain_core.runnables import Runnable

from platform_core.runtime.callback import ModelTrace
from platform_core.runtime.state import StepFailure
from platform_core.runtime.streaming.batcher import DeltaBatcher, Publish


async def call_model(
    chat: Runnable[Any, BaseMessage],
    messages: list[BaseMessage],
    callback: ModelTrace,
    *,
    stream: bool,
    publish: Publish | None,
    header: dict[str, Any],
) -> AIMessage:
    config: Any = {"callbacks": [callback]}
    if not stream:
        message = await chat.ainvoke(messages, config=config)
    else:
        batcher = DeltaBatcher(publish, header) if publish else None
        total: Any = None
        async for chunk in chat.astream(messages, config=config):
            total = chunk if total is None else total + chunk
            if batcher and isinstance(chunk, AIMessageChunk):
                await batcher.add(chunk)
        if batcher:
            await batcher.flush()
        if total is None:
            raise StepFailure("invalid_response", "The model returned nothing")
        message = message_chunk_to_message(total)
    if not isinstance(message, AIMessage):
        raise StepFailure("invalid_response", "Expected an AI message")
    return message
