"""Exercise actual process death after the split checkpoint, before the first model response."""

import asyncio
import os
import subprocess
import sys

import pytest
from sqlalchemy import func, update

from platform_api.deps import get_store
from platform_db import get_engine
from platform_db.models import Job
from scripts.playground_demo import seed

from .conftest import SAMPLE
from .test_playground import work

# os._exit ends the process at once, with no cleanup, like a kill, and works the same on every OS.
KILLED = 70
CRASH = f"""
import os
import platform_core.runtime.loop as loop
from platform_worker.__main__ import main

def interrupt(*args):
    os._exit({KILLED})

loop.make_chat_model=interrupt
main()
"""


@pytest.mark.db
def test_replacement_worker_resumes_reader(client):
    seed(client)
    engine = client.app.dependency_overrides[get_engine]()
    store = client.app.dependency_overrides[get_store]()
    blob = client.post("/blobs", files={"file": ("sample.pdf", SAMPLE.read_bytes())}).json()
    body = {"agent": "sample.reader", "input": {"document": blob}}
    rid = client.post("/runs", json=body).raise_for_status().json()["run_id"]
    env = dict(
        os.environ,
        DATABASE_URL=engine.url.render_as_string(hide_password=False),
        BLOB_DIR=str(store.root),
        LLM_MODE="fake",
    )
    first = subprocess.run([sys.executable, "-c", CRASH], env=env, timeout=30, check=False)
    assert first.returncode == KILLED
    assert client.get(f"/runs/{rid}").json()["status"] == "running"
    # Advance only the scratch job's lease rather than sleeping through the visibility timeout.
    with engine.begin() as db:
        db.execute(update(Job).values(locked_until=func.now()))
    asyncio.run(work(client))
    result = client.get(f"/runs/{rid}").json()
    assert result["status"] == "succeeded", result.get("error")
    assert len(result["output"]["pages"]) == 7
    events = client.get(f"/runs/{rid}/events?after=0").json()
    assert [e["kind"] for e in events].count("run_started") == 1
    assert sum(e["data"].get("tool") == "split_document" for e in events) == 1
    assert [e["seq"] for e in events] == list(range(1, len(events) + 1))
