import asyncio

import httpx
import pytest
from sqlalchemy import func, update
from sqlalchemy.orm import Session

from platform_api.deps import get_store
from platform_core.config import Settings
from platform_core.definitions.runs import Run, RunEvent
from platform_core.models import OktaTokenSource
from platform_db import get_engine
from platform_db.checkpoints import checkpoints
from platform_db.models import Job
from platform_db.repositories.jobs import LostLease, claim, owned
from platform_worker import process_one
from scripts.playground_demo import seed

from .conftest import SAMPLE

pytestmark = pytest.mark.db


async def work(client):
    settings = Settings(_env_file=None, llm_mode="fake")
    engine = client.app.dependency_overrides[get_engine]()
    store = client.app.dependency_overrides[get_store]()
    async with checkpoints(engine) as saver:
        with httpx.Client() as http:
            assert await process_one(engine, saver, settings, OktaTokenSource(settings, http), store)


def test_playground(client):
    seed(client)
    agent = "sample.reader"
    assert client.get(f"/agents/{agent}/graph").json()["nodes"][0]["locked"]
    session = client.post("/sessions", json={"agent": agent}).json()["id"]
    request = {"agent": agent, "session_id": session, "input": {}}
    assert client.post("/runs", json=request).status_code == 422
    blob = client.post("/blobs", files={"file": ("sample.pdf", SAMPLE.read_bytes())}).json()
    request["input"] = {"document": blob}
    rid = client.post("/runs", json=request).raise_for_status().json()["run_id"]
    path = f"/runs/{rid}"
    assert client.get(path).json()["status"] == "queued"
    asyncio.run(work(client))
    run = client.get(path).json()
    assert run["status"] == "succeeded", run.get("error")
    Run.model_validate(run)
    assert len(run["items"]) == 7 and "Laboratory Results" in run["output"]["pages"][4]["text"]
    assert run["usage"]["model_calls"] == 15 and run["usage"]["tool_calls"] == 8
    events = client.get(path + "/events?after=0").json()
    for i, event in enumerate(events):
        assert RunEvent.model_validate(event).seq == i + 1
    assert any(e["data"]["context"]["tool_results"] for e in events if e["kind"] == "model_call")
    stream = client.get(path + "/events", headers={"Last-Event-ID": "2"}).text
    assert stream.startswith("id: 3\n") and "event: done" in stream
    coder = {"agent": "sample.coder", "version": "1.0.0", "input": run["output"]}
    rid = client.post("/runs", json=coder).raise_for_status().json()["run_id"]
    asyncio.run(work(client))
    assert client.get(f"/runs/{rid}").json()["items"][0]["collection"] == "findings"
    assert len(client.get("/runs?version=draft").json()) == 1
    client.delete(f"/sessions/{session}")
    assert client.post("/runs", json=request).status_code == 409


def test_expired_lease_and_cancel(client):
    seed(client)
    engine = client.app.dependency_overrides[get_engine]()
    body = dict(agent="sample.coder", input={"pages": []})
    rid = client.post("/runs", json=body).json()["run_id"]
    with Session(engine) as db, db.begin():
        stale = claim(db)
        with Session(engine) as other:
            assert claim(other) is None
        db.execute(update(Job).values(locked_until=func.now()))
    with Session(engine) as db, pytest.raises(LostLease):
        owned(db, stale)
    client.post(f"/runs/{rid}/cancel")
    asyncio.run(work(client))
    assert client.get(f"/runs/{rid}").json()["status"] == "cancelled"


def test_large_trace_payload_and_draft_snapshot(client):
    seed(client)
    pages = [dict(page=1, text="a" * 40000)]
    rid = client.post("/runs", json={"agent": "sample.coder", "input": {"pages": pages}}).json()["run_id"]
    client.put("/agents/sample.coder/draft", json={"definition": {"steps": []}})
    asyncio.run(work(client))
    assert client.get(f"/runs/{rid}").json()["status"] == "succeeded"
    path = f"/runs/{rid}/events"
    event = next(e for e in client.get(path + "?after=0").json() if e["kind"] == "step_started")
    assert event["blob"]["sha256"] and "inputs" not in event["data"]
    full = client.get(path + "/" + event["id"] + "/payload").json()
    assert full["inputs"]["pages"] == pages
