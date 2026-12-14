"""Starting and waiting for application runs, and reading their child runs."""

import time

import httpx

DONE = ("succeeded", "failed", "cancelled")


def start(api: httpx.Client, app: str, case_key: str, inputs: dict) -> dict:
    body = {"case_key": case_key, "input": inputs}
    return api.post(f"/applications/{app}/runs", json=body).raise_for_status().json()


def wait(api: httpx.Client, run_id: str, timeout_s: float = 120) -> dict:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        run = api.get(f"/runs/{run_id}").raise_for_status().json()
        if run["status"] in DONE:
            return run
        time.sleep(0.2)
    raise TimeoutError(f"run {run_id} did not finish in {timeout_s}s")


def children(api: httpx.Client, run: dict) -> list[dict]:
    return [api.get(f"/runs/{c['run_id']}").raise_for_status().json() for c in run["children"]]


def overlap(a: dict, b: dict) -> bool:
    return a["started_at"] < b["ended_at"] and b["started_at"] < a["ended_at"]


def wait_feedback(api: httpx.Client, feedback_id: str, timeout_s: float = 60) -> dict:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        feedback = api.get(f"/feedback/{feedback_id}").raise_for_status().json()
        if feedback["status"] != "queued":
            return feedback
        time.sleep(0.2)
    raise TimeoutError(f"feedback {feedback_id} was not processed")
