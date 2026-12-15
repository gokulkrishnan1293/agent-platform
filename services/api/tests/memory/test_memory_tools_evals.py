"""Memory tools in evals: a `frozen` eval run may search its snapshot but never writes."""

import pytest

from scripts.playground_demo import seed

from .support import AGENT, drain, memory
from .tools_support import memory_events, publish_with_tools, run_version

pytestmark = pytest.mark.db


def test_frozen_eval_runs_recall_from_the_snapshot_and_write_nothing(client):
    seed(client)
    version = publish_with_tools(client, max_items=0)
    for i in range(3):
        run_version(client, version, f"Chest pain case {i}")
    (lesson,) = memory(client, written_by="agent")
    assert lesson["status"] == "active"
    eval_set = client.post(f"/agents/{AGENT}/eval-sets", json={"name": "frozen"}).json()
    case = {"input": {"pages": [{"page": 1, "text": "x"}]}, "expected": {"findings": []}}
    client.post(f"/eval-sets/{eval_set['id']}/cases", json=case)
    body = {"eval_set": eval_set["id"], "version": version, "memory_mode": "frozen"}
    started = client.post("/eval-runs", json=body)
    assert started.status_code == 202, started.json()
    client.post(f"/memory/{lesson['id']}/retire")
    drain(client)
    result = client.get(f"/eval-runs/{started.json()['eval_run_id']}").json()["results"][0]
    (read,) = memory_events(client, result["run_id"], "memory_read", "recall_memory")
    assert [i["memory_id"] for i in read["items"]] == [lesson["id"]]
    events = client.get(f"/runs/{result['run_id']}/events?after=0").json()
    assert not any(e["kind"] == "memory_write" for e in events)
    calls = {n for e in events if e["kind"] == "model_call" for n in e["data"]["tool_calls_requested"]}
    assert calls == {"recall_memory", "submit_output"}
    assert client.get(f"/memory/{lesson['id']}").json()["case_count"] == 3
