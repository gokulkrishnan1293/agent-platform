from platform_core.memory import Event, episode_body, episode_text


def test_episode_from_events():
    events = [
        Event("step_started", "read", {}),
        Event("model_call", "read", {}),
        Event("tool_call", "read", dict(tool="read_page", called_by="model", status="ok", args={"page": 3})),
        Event("tool_call", "read", dict(tool="read_page", called_by="model", status="ok", args={"page": 9})),
        Event("validation", "read", {"passed": False}),
        Event("model_call", "read", {}),
        Event("validation", "read", {"passed": True}),
    ]
    body = episode_body(events, {"pages": [{"page": 3}]}, {"tokens_in": 5})
    assert body["steps"] == [dict(step_id="read", tool_calls={"read_page": 2}, turns=2)]
    assert [(f["ref"], f["cited"]) for f in body["fetched"]] == [
        ("read_page(page=3)", True),
        ("read_page(page=9)", False),
    ]
    assert body["retries"] == [dict(step_id="read", changed_result=True)]
    text = episode_text({"source": "er"}, body, {"pages": 1})
    assert text == "Episode for source=er: 1 steps, read_page x2; 1 fetched objects cited; returned 1 pages."


def test_a_retry_that_never_passes_did_not_change_the_result():
    events = [
        Event("step_started", "read", {}),
        Event("validation", "read", {"passed": False}),
        Event("validation", "read", {"passed": False}),
        Event("step_started", "code", {}),
        Event("validation", "code", {"passed": True}),
    ]
    body = episode_body(events, {}, None)
    assert body["retries"] == [dict(step_id="read", changed_result=False)]
