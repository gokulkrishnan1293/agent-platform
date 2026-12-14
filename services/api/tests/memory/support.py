"""Memory test helpers: drain every job kind with the fake model, run and correct the sample coder."""

import asyncio

import httpx

from platform_api.deps import get_store
from platform_core.config import Settings
from platform_core.models import OktaTokenSource
from platform_db import get_engine
from platform_db.checkpoints import checkpoints
from platform_worker import process_feedback, process_one, process_promotion, process_score

AGENT = "sample.coder"


async def _drain(client) -> None:
    settings = Settings(_env_file=None, llm_mode="fake")
    engine = client.app.dependency_overrides[get_engine]()
    store = client.app.dependency_overrides[get_store]()
    async with checkpoints(engine) as saver:
        with httpx.Client() as http:
            tokens = OktaTokenSource(settings, http)
            while (
                await process_one(engine, saver, settings, tokens, store)
                or await process_score(engine, settings, tokens, store)
                or await process_feedback(engine, settings, tokens, store)
                or process_promotion(engine)
            ):
                pass


def drain(client) -> None:
    asyncio.run(_drain(client))


def run(client, text: str, memory_mode: str = "on") -> dict:
    body = {"agent": AGENT, "version": "1.0.0", "memory_mode": memory_mode}
    body["input"] = {"pages": [{"page": 1, "text": text}]}
    rid = client.post("/runs", json=body).raise_for_status().json()["run_id"]
    drain(client)
    return client.get(f"/runs/{rid}").json()


def correct(client, run_id: str, evidence: str = "page 1 quote") -> dict:
    output = {"findings": [{"code": "sample", "evidence": evidence}]}
    sent = client.post(f"/runs/{run_id}/feedback", json={"output": output})
    assert sent.status_code == 202, sent.json()
    drain(client)
    return client.get(f"/feedback/{sent.json()['feedback_id']}").json()


def memory(client, **filters) -> list[dict]:
    return client.get(f"/agents/{AGENT}/memory", params=filters).json()
