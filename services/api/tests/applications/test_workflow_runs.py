"""Workflow runs: parallel steps, for_each child runs, the run view, cancelling and resuming."""

from types import SimpleNamespace

import pytest
from sqlalchemy.orm import Session

from platform_core.definitions.applications import WorkflowAgentStep
from platform_db import get_engine
from platform_worker.children import ensure_child
from scripts.playground_demo import seed
from services.api.tests.memory.support import AGENT, drain

from .workflows import BATCH, PAGES, PARALLEL

pytestmark = pytest.mark.db


def _published(client, name: str, definition: dict) -> None:
    client.post("/applications", json={"name": name}).raise_for_status()
    saved = client.put(f"/applications/{name}/draft", json={"definition": definition}).json()
    assert saved["validation"]["problems"] == [], saved["validation"]
    body = {"version": "0.1.0", "ungated": True}
    client.post(f"/applications/{name}/draft/publish", json=body).raise_for_status()


def _run(client, name: str, case_key: str, inputs: dict) -> dict:
    sent = client.post(f"/applications/{name}/runs", json={"case_key": case_key, "input": inputs})
    assert sent.status_code == 202, sent.json()
    assert sent.json()["application_version"] == "0.1.0"
    drain(client)
    return client.get(f"/runs/{sent.json()['run_id']}").json()


def test_parallel_steps_run_and_their_outputs_meet_in_the_output(client):
    seed(client)
    _published(client, "both", PARALLEL)
    done = _run(client, "both", "C-1", {"pages": PAGES, "final_codes": [{"code": "x", "quote": "q"}]})
    assert done["status"] == "succeeded", done
    assert done["output"]["mapped"] == [{"code": "x", "evidence": "q"}] and done["output"]["coded"]
    assert done["application_version"] == "0.1.0" and "agent" not in done
    [child] = done["children"]
    assert (child["step_id"], child["agent"], child["status"]) == ("code", AGENT, "succeeded")
    run = client.get(f"/runs/{child['run_id']}").json()
    assert run["parent_run_id"] == done["id"] and run["case_key"] == "C-1"
    assert done["usage"]["model_calls"] >= run["usage"]["model_calls"] > 0
    events = client.get(f"/runs/{done['id']}/events", params={"after": 0}).json()
    finished = [e for e in events if e["kind"] == "step_finished" and e.get("step_id") == "code"]
    assert finished[0]["data"]["child_run_id"] == child["run_id"]
    top = {r["id"] for r in client.get("/runs").json()}
    assert done["id"] in top and child["run_id"] not in top
    nested = client.get("/runs", params={"parent_run_id": done["id"]}).json()
    assert [r["id"] for r in nested] == [child["run_id"]]


def test_a_for_each_agent_step_runs_one_child_per_item(client):
    seed(client)
    _published(client, "batch", BATCH)
    done = _run(client, "batch", "B-1", {"cases": [{"pages": PAGES}, {"pages": PAGES}]})
    assert done["status"] == "succeeded", done
    assert len(done["output"]["results"]) == 2
    indexes = sorted(c["item_index"] for c in done["children"])
    assert indexes == [0, 1]
    keys = {client.get(f"/runs/{c['run_id']}").json()["case_key"] for c in done["children"]}
    assert keys == {"B-1/0", "B-1/1"}


def test_cancelling_a_queued_workflow_run_starts_no_children(client):
    seed(client)
    _published(client, "batch", BATCH)
    sent = client.post("/applications/batch/runs", json={"case_key": "B-2", "input": {"cases": []}}).json()
    assert client.post(f"/runs/{sent['run_id']}/cancel").json()["requested"] is True
    drain(client)
    done = client.get(f"/runs/{sent['run_id']}").json()
    assert done["status"] == "cancelled" and done["children"] == []


def test_a_resumed_workflow_finds_its_children_instead_of_starting_new_ones(client):
    seed(client)
    _published(client, "batch", BATCH)
    done = _run(client, "batch", "B-3", {"cases": [{"pages": PAGES}, {"pages": PAGES}]})
    second = next(c["run_id"] for c in done["children"] if c["item_index"] == 1)
    work = SimpleNamespace(run_id=done["id"], children={})
    step = WorkflowAgentStep.model_validate(BATCH["steps"][0])
    with Session(client.app.dependency_overrides[get_engine]()) as db:
        assert ensure_child(db, work, step, {"pages": PAGES}, 1)[1] == second
