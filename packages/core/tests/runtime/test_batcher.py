import asyncio
import json

from langchain_core.messages import AIMessageChunk

from platform_core.runtime.streaming import DeltaBatcher


def test_fragments_merge_by_kind_and_tool_names_carry_over():
    sent: list[str] = []
    batcher = DeltaBatcher(sent.append, {"turn": 1}, interval=3600)
    chunks = [
        AIMessageChunk(content="", additional_kwargs={"reasoning_content": "think "}),
        AIMessageChunk(content="", additional_kwargs={"reasoning_content": "more"}),
        AIMessageChunk(content="Checking"),
        AIMessageChunk(
            content="", tool_call_chunks=[{"name": "lookup", "args": '{"q"', "id": "c", "index": 0}]
        ),
        AIMessageChunk(
            content="", tool_call_chunks=[{"name": None, "args": ': "x"}', "id": None, "index": 0}]
        ),
        AIMessageChunk(
            content="", tool_call_chunks=[{"name": "submit_output", "args": "{}", "id": "d", "index": 1}]
        ),
    ]

    async def feed():
        for chunk in chunks:
            await batcher.add(chunk)
        assert sent == []
        await batcher.flush()

    asyncio.run(feed())
    assert [json.loads(p)["parts"] for p in sent] == [
        [
            {"type": "reasoning", "text": "think more"},
            {"type": "text", "text": "Checking"},
            {"type": "tool_args", "call": 0, "tool": "lookup", "text": '{"q": "x"}'},
            {"type": "tool_args", "call": 1, "tool": "submit_output", "text": "{}"},
        ]
    ]


def test_a_due_batch_is_sent_as_fragments_arrive():
    sent: list[str] = []
    batcher = DeltaBatcher(sent.append, {"turn": 1}, interval=0)

    async def feed():
        for word in ("one ", "two"):
            await batcher.add(AIMessageChunk(content=word))

    asyncio.run(feed())
    assert [json.loads(p)["parts"][0]["text"] for p in sent] == ["one ", "two"]
