"""Create a sample application against a local API: link sample.coder with a feedback policy whose mapper
reads the consuming system's format, run one case and send its final answer. Run playground_demo.py first."""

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


def main(api: httpx.Client, case_key: str = "CLAIM-1") -> None:
    if api.get(f"/applications/{APP}").status_code == 404:
        api.post("/applications", json={"name": APP, "description": "Sample consumer"}).raise_for_status()
    link = {"version": "1.0.0", "feedback_policy": POLICY}
    api.put(f"/applications/{APP}/agents/{AGENT}", json=link).raise_for_status()
    body = {"agent": AGENT, "case_key": case_key, "input": {"pages": [{"page": 1, "text": "Chest pain"}]}}
    run = wait(api, api.post(f"/applications/{APP}/runs", json=body).raise_for_status().json()["run_id"])
    print(f"run {run['id']} {run['status']}")
    answer = {"final_codes": [{"code": "sample", "quote": "page 1: chest pain"}], "decision": "uphold"}
    sent = {"agent": AGENT, "case_key": case_key, "revision": 1, "final_answer": answer, "source": "demo"}
    print(api.post(f"/applications/{APP}/feedback", json=sent).raise_for_status().json())


if __name__ == "__main__":
    with httpx.Client(base_url="http://localhost:8000") as client:
        main(client, *sys.argv[1:2])
