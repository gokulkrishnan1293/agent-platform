import json

from platform_core.runtime.streaming import LIMIT, pack

from .streaming_fixture import run_step


def _joined(payloads: list[str], kind: str, tool: str | None = None) -> str:
    parts = [p for payload in payloads for p in json.loads(payload)["parts"]]
    return "".join(p["text"] for p in parts if p["type"] == kind and (tool is None or p.get("tool") == tool))


def test_deltas_join_up_to_the_final_message(tmp_path):
    output, events, payloads = run_step(tmp_path, {"reasoning": {"effort": "medium"}})
    call = next(data for kind, data in events if kind == "model_call")
    assert payloads, "a streamed call sends deltas"
    first = json.loads(payloads[0])
    assert first["run_id"] == "run_test" and first["step_id"] == "answer" and first["turn"] == 1
    assert first["item_index"] is None
    assert _joined(payloads, "reasoning") == call["reasoning"] == call["reasoning_summary"]
    assert _joined(payloads, "text") == call["decision_summary"]
    assert json.loads(_joined(payloads, "tool_args", "submit_output")) == output
    assert call["reasoning_tokens"] > 0 and call["tokens_out"] > call["reasoning_tokens"]


def test_without_reasoning_no_reasoning_is_recorded_or_sent(tmp_path):
    _, events, payloads = run_step(tmp_path, {})
    call = next(data for kind, data in events if kind == "model_call")
    assert "reasoning_tokens" not in call and "reasoning" not in call
    assert _joined(payloads, "reasoning") == ""


def test_streaming_off_gives_the_same_result_without_deltas(tmp_path):
    streamed, events_on, _ = run_step(tmp_path, {"reasoning": {"effort": "low"}})
    plain, events_off, payloads = run_step(tmp_path, {"reasoning": {"effort": "low"}}, streaming=False)
    assert plain == streamed and payloads == []
    on, off = (next(d for k, d in e if k == "model_call") for e in (events_on, events_off))
    assert on["reasoning"] == off["reasoning"] and on["tool_calls_requested"] == off["tool_calls_requested"]


def test_payloads_stay_under_the_limit_and_keep_order():
    header = {"run_id": "run_x", "step_id": "s", "item_index": None, "turn": 1}
    parts = [
        {"type": "reasoning", "text": "é" * 9000},
        {"type": "text", "text": 'quote " and newline \n ' * 500},
        {"type": "tool_args", "call": 0, "tool": "submit_output", "text": "{}"},
    ]
    payloads = pack(header, parts)
    assert len(payloads) > 2 and all(len(p.encode()) <= LIMIT for p in payloads)
    pieces = [part for p in payloads for part in json.loads(p)["parts"]]
    for original in parts:
        same = [p["text"] for p in pieces if p["type"] == original["type"]]
        assert "".join(same) == original["text"]
    assert [p["type"] for p in pieces] == sorted(
        (p["type"] for p in pieces), key=["reasoning", "text", "tool_args"].index
    )
