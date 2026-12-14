"""Helpers for the eval API tests: drain the job queue with the fake model, and the coder's offline output."""

import asyncio

import httpx

from platform_api.deps import get_store
from platform_core.config import Settings
from platform_core.models import OktaTokenSource
from platform_db import get_engine
from platform_db.checkpoints import checkpoints
from platform_worker import process_one, process_score

PAGES = {"pages": [{"page": 1, "text": "Chest pain"}]}
OFFLINE = {"findings": [{"code": "sample", "evidence": "sample"}]}
"""What sample.coder answers with LLM_MODE=fake."""


async def _drain(client) -> None:
    settings = Settings(_env_file=None, llm_mode="fake")
    engine = client.app.dependency_overrides[get_engine]()
    store = client.app.dependency_overrides[get_store]()
    async with checkpoints(engine) as saver:
        with httpx.Client() as http:
            tokens = OktaTokenSource(settings, http)
            while await process_one(engine, saver, settings, tokens, store) or await process_score(
                engine, settings, tokens, store
            ):
                pass


def drain(client) -> None:
    asyncio.run(_drain(client))


def eval_run(client, eval_set: str, **extra) -> dict:
    started = client.post("/eval-runs", json={"eval_set": eval_set, **extra})
    assert started.status_code == 202, started.json()
    drain(client)
    return client.get(f"/eval-runs/{started.json()['eval_run_id']}").json()
