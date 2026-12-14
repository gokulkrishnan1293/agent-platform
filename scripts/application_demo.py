"""Create a sample application against a local API: a one-step workflow running sample.coder with a feedback
policy whose mapper reads the consuming system's format; run one case and send its final answer.
Run playground_demo.py first."""

import sys
import time

import httpx

APP, AGENT = "sample_claims", "sample.coder"
POLICY = {
    "key": "case_key",
    "window_days": 14,
    "mapper": {"name": "sample_final_to_findings", "version": "1"},
    "collections": {"findings": {"match": ["code"], "compare": {"evidence": "exact"}}},
}


def wait(api: httpx.Client, run_id: str) -> dict:
    for _ in range(120):
        run = api.get(f"/runs/{run_id}").raise_for_status().json()
        if run["status"] not in ("queued", "running"):
            return run
        time.sleep(0.5)
    raise TimeoutError(f"run {run_id} did not finish; is the worker running?")


def workflow(api: httpx.Client) -> dict:
    """The coder alone, with its own contracts: each input field comes from the run input of the same name."""
    contracts = api.get(f"/agents/{AGENT}/versions/1.0.0").raise_for_status().json()["definition"]
    inputs = {name: f"$input.{name}" for name in contracts["input_schema"].get("properties") or {}}
    step = {"id": "code", "type": "agent", "agent": {"name": AGENT, "version": "1.0.0"}, "inputs": inputs}
    step["feedback_policy"] = POLICY
    return {key: contracts[key] for key in ("input_schema", "output_schema")} | {"steps": [step]}


def main(api: httpx.Client, case_key: str = "CLAIM-1") -> None:
    if api.get(f"/applications/{APP}").status_code == 404:
        api.post("/applications", json={"name": APP, "description": "Sample consumer"}).raise_for_status()
    api.put(f"/applications/{APP}/draft", json={"definition": workflow(api)}).raise_for_status()
    changes = api.get(f"/applications/{APP}/draft/changes").raise_for_status().json()
    if not changes["same_as_live"]:
        version = {"version": changes["proposed_version"], "ungated": True, "note": "demo workflow"}
        api.post(f"/applications/{APP}/draft/publish", json=version).raise_for_status()
    body = {"case_key": case_key, "input": {"pages": [{"page": 1, "text": "Chest pain"}]}}
    run = wait(api, api.post(f"/applications/{APP}/runs", json=body).raise_for_status().json()["run_id"])
    print(f"run {run['id']} {run['status']}")
    answer = {"final_codes": [{"code": "sample", "quote": "page 1: chest pain"}], "decision": "uphold"}
    sent = {"agent": AGENT, "case_key": case_key, "revision": 1, "final_answer": answer, "source": "demo"}
    print(api.post(f"/applications/{APP}/feedback", json=sent).raise_for_status().json())


if __name__ == "__main__":
    with httpx.Client(base_url="http://localhost:8000") as client:
        main(client, *sys.argv[1:2])
