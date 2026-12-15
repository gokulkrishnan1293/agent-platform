"""The loop sends each turn's message back unchanged: thinking the library keeps reaches the next request."""

from langchain_core.messages import AIMessage

from platform_core.models.fake_stream import FakeStreamingChat

from .streaming_fixture import run_step

BLOCKS = [{"type": "thinking", "thinking": "turn one", "signature": "sig1"}]


def _reply(name, args, turn, **kwargs):
    return AIMessage(
        content="", tool_calls=[dict(name=name, args=args, id=f"c{turn}")], additional_kwargs=kwargs
    )


def test_turn_twos_request_carries_turn_ones_thinking(tmp_path, monkeypatch):
    replies = iter([
        _reply("submit_output", {}, 1, reasoning_content="turn one", thinking_blocks=BLOCKS),
        _reply("submit_output", {"answer": "a", "note": "n"}, 2, reasoning_content="turn two"),
    ])  # fmt: skip
    seen: list[list] = []

    def make(settings, tokens, model, specs, messages):
        seen.append(list(messages))
        return FakeStreamingChat(message=next(replies))

    monkeypatch.setattr("platform_core.runtime.loop.make_chat_model", make)
    output, events, _ = run_step(tmp_path, {"reasoning": {"budget_tokens": 2000}, "max_tokens": 8000})
    assert output == {"answer": "a", "note": "n"}
    sent_back = [m for m in seen[1] if isinstance(m, AIMessage)]
    assert sent_back[0].additional_kwargs["thinking_blocks"] == BLOCKS
    calls = [d for k, d in events if k == "model_call"]
    assert [c["reasoning"] for c in calls] == ["turn one", "turn two"]
    assert calls[1]["context"]["history"] > calls[0]["context"]["history"]


def test_redacted_thinking_is_marked(tmp_path, monkeypatch):
    reply = _reply(
        "submit_output",
        {"answer": "a", "note": "n"},
        1,
        thinking_blocks=[{"type": "redacted_thinking", "data": "x"}],
    )
    monkeypatch.setattr(
        "platform_core.runtime.loop.make_chat_model", lambda *_: FakeStreamingChat(message=reply)
    )
    _, events, _ = run_step(tmp_path, {})
    call = next(d for k, d in events if k == "model_call")
    assert call["reasoning_redacted"] is True and "reasoning_summary" not in call
