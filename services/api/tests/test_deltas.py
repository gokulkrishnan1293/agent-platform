"""Deltas on the SSE stream: a workflow run's stream carries its child run's model output, then the events."""

import asyncio
import json

import pytest

from platform_api.runs import stream
from platform_db import get_engine
from scripts.playground_demo import seed
from services.api.tests.applications.support import one_step, publish
from services.api.tests.memory.support import drain

pytestmark = pytest.mark.db


async def _listen(engine, run_id: str, frames: list[str]) -> None:
    async for frame in stream(engine, run_id, 0):
        frames.append(frame)
        if frame.startswith("event: done"):
            return


async def _run_while_listening(client, run_id: str) -> list[str]:
    engine = client.app.dependency_overrides[get_engine]()
    frames: list[str] = []
    listener = asyncio.create_task(_listen(engine, run_id, frames))
    await asyncio.sleep(0.5)  # LISTEN before the worker starts
    await asyncio.to_thread(drain, client)
    await asyncio.wait_for(listener, timeout=30)
    return frames


def _data(frame: str) -> dict:
    return json.loads(frame.split("data: ", 1)[1])


def test_a_consumer_sees_child_run_deltas_then_the_validated_output(client):
    seed(client)
    client.post("/applications", json={"name": "claims"}).raise_for_status()
    one_step(client, "claims")
    publish(client, "claims")
    body = {"case_key": "D-1", "input": {"pages": [{"page": 1, "text": "Chest pain"}]}}
    run_id = client.post("/applications/claims/runs", json=body).json()["run_id"]
    frames = asyncio.run(_run_while_listening(client, run_id))
    done = client.get(f"/runs/{run_id}").json()
    assert done["status"] == "succeeded", done
    child = done["children"][0]["run_id"]
    deltas = [_data(f) for f in frames if f.startswith("event: delta")]
    assert deltas and {d["run_id"] for d in deltas} == {child}
    assert all(not f.startswith("id:") for f in frames if f.startswith("event: delta"))
    args = "".join(
        p["text"]
        for d in deltas
        for p in d["parts"]
        if p["type"] == "tool_args" and p["tool"] == "submit_output"
    )
    assert json.loads(args) == client.get(f"/runs/{child}").json()["output"]
    finished = next(i for i, f in enumerate(frames) if "event: run_finished" in f)
    last_delta = max(i for i, f in enumerate(frames) if f.startswith("event: delta"))
    assert last_delta < finished
    page = client.get(f"/runs/{run_id}/events", params={"after": 0}).json()
    assert all(e["kind"] != "delta" for e in page)
