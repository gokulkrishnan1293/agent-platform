"""The slice 8 "done when", one check at a time; each returns what it saw and raises when it fails."""

import time

import httpx

from scripts.workflow_demo import build, runs
from scripts.workflow_demo.stack import Stack

APP, BATCH = "demo_appeal", "demo_batch"
PAGES = [{"page": 1, "text": "Chest pain"}]


def check(ok: bool, message: str) -> str:
    if not ok:
        raise AssertionError(message)
    return message


def parallel_run(api: httpx.Client) -> dict:
    """Publishes 0.1.0 and runs it: two child runs that overlap. Returns the uploaded document."""
    build.application(api, APP, build.parallel())
    check(build.publish(api, APP) == "0.1.0", "first version is 0.1.0")
    blob = build.upload(api)
    document = {"blob_id": blob["blob_id"], "sha256": blob["sha256"]}
    started = runs.start(api, APP, "APPEAL-1", {"document": document})
    run = runs.wait(api, started["run_id"])
    check(run["status"] == "succeeded", f"workflow run {run['status']}: {run.get('error')}")
    kids = runs.children(api, run)
    agents = sorted(k["agent"] for k in kids)
    check(agents == [build.AUDITOR, build.CODER], f"child runs are the two agents: {agents}")
    check(runs.overlap(*kids), "the two child runs overlap in time")
    print(f"  workflow run {run['id']}: children {[k['id'] for k in kids]}, overlapping")
    return document


def feedback_lands(api: httpx.Client) -> str:
    answer = {"final_codes": [{"code": "sample", "quote": "the coder's final quote"}], "decision": "uphold"}
    body = {"agent": build.CODER, "case_key": "APPEAL-1", "revision": 1, "final_answer": answer}
    sent = api.post(f"/applications/{APP}/feedback", json=body).raise_for_status().json()
    feedback = runs.wait_feedback(api, sent["feedback_id"])
    check(feedback["status"] == "processed", f"feedback {feedback['status']}: {feedback.get('error')}")
    params = {"kind": "correction"}
    scope = f"/applications/{APP}/agents/{{}}/memory"
    memory = {a: api.get(scope.format(a), params=params).json() for a in (build.CODER, build.AUDITOR)}
    check(bool(memory[build.CODER]), "the feedback made corrections in the coder's scope")
    check(memory[build.AUDITOR] == [], "and none in the auditor's")
    return (
        f"feedback for the coder: {len(memory[build.CODER])} correction(s) in its scope, 0 in the auditor's"
    )


def rollback(api: httpx.Client, document: dict) -> str:
    definition = build.parallel()
    definition["steps"][3]["memory_mode"] = "off"
    build.save(api, APP, definition)
    check(build.publish(api, APP) == "0.2.0", "second version is 0.2.0")
    api.post(f"/applications/{APP}/versions/0.1.0/make-live").raise_for_status()
    started = runs.start(api, APP, "APPEAL-2", {"document": document})
    return check(
        started["application_version"] == "0.1.0", "after 0.2.0, making 0.1.0 live: new runs use 0.1.0"
    )


def killed_worker(api: httpx.Client, stack: Stack, worker) -> str:
    """Kills the worker once a child run has succeeded; a new worker finishes without re-running it."""
    build.application(api, BATCH, build.batch())
    build.publish(api, BATCH)
    cases = [{"pages": PAGES} for _ in range(40)]
    run_id = runs.start(api, BATCH, "BATCH-1", {"cases": cases})["run_id"]
    before: dict[str, str] = {}
    while not before:
        run = api.get(f"/runs/{run_id}").json()
        before = {k["id"]: k["ended_at"] for k in runs.children(api, run) if k["status"] == "succeeded"}
        time.sleep(0.05)
    worker.kill()
    worker.wait()
    check(api.get(f"/runs/{run_id}").json()["status"] == "running", "killed mid-workflow")
    stack.worker()
    run = runs.wait(api, run_id, timeout_s=180)
    check(run["status"] == "succeeded", f"resumed workflow {run['status']}: {run.get('error')}")
    after = {k["id"]: k for k in runs.children(api, run)}
    check(len(after) == len(cases), f"one child run per case: {len(after)}")
    kept = all(after[i]["ended_at"] == ended for i, ended in before.items())
    return check(kept, f"killed after {len(before)} child runs succeeded; resumed without re-running them")
