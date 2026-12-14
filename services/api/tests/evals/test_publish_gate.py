"""Slice 5's check: below the gate is refused, a passing draft publishes, eval runs compare."""

import pytest

from scripts.playground_demo import seed

from .support import OFFLINE, PAGES, eval_run

pytestmark = pytest.mark.db
SCORING = {"collections": {"findings": {"match": ["code"], "compare": {"evidence": "exact"}}}}
MISSED = {"findings": [{"code": "I21.4", "evidence": "STEMI"}]}


def _gate(client, gate):
    draft = client.get("/agents/sample.coder/draft").json()["definition"]
    client.put("/agents/sample.coder/draft", json={"definition": draft | {"eval_gate": gate}})


def test_gate_refuses_then_publishes_and_runs_compare(client):
    seed(client)
    eval_set = client.post(
        "/agents/sample.coder/eval-sets", json={"name": "golden", "scoring": SCORING}
    ).json()
    cases = f"/eval-sets/{eval_set['id']}/cases"
    good = client.post(cases, json={"input": PAGES, "expected": OFFLINE, "tags": ["easy"]}).json()[0]
    bad = client.post(cases, json={"input": PAGES, "expected": MISSED}).json()[0]
    _gate(client, {"eval_set": "golden", "min": {"f1.findings": 0.9}})
    assert client.get("/agents/sample.coder/gate").json()["reason"].startswith("run evals")

    first = eval_run(client, eval_set["id"], concurrency=1)
    assert first["status"] == "succeeded" and first["progress"] == {"cases": 2, "scored": 2}
    by_case = {r["case_id"]: r for r in first["results"]}
    assert by_case[good["id"]]["passed"] and not by_case[bad["id"]]["passed"]
    assert {d["kind"] for d in by_case[bad["id"]]["diff"]} == {"missed", "extra"}
    assert first["summary"]["metrics"]["f1.findings"] == 0.5 and first["summary"]["pass_rate"] == 0.5

    refused = client.post("/agents/sample.coder/draft/publish", json={"version": "1.1.0"})
    assert refused.status_code == 409
    assert refused.json()["error"]["details"][0]["code"] == "gate_not_met"
    changes = client.get("/agents/sample.coder/draft/changes").json()
    assert changes["gate"]["rows"][0]["value"] == 0.5 and changes["blocking"][0]["code"] == "gate_not_met"

    client.put(f"/eval-cases/{bad['id']}", json={"input": PAGES, "expected": OFFLINE})
    second = eval_run(client, eval_set["id"])
    assert second["summary"]["metrics"]["f1.findings"] == 1.0
    assert {r["case_revision"] for r in second["results"]} == {1, 2}
    published = client.post("/agents/sample.coder/draft/publish", json={"version": "1.1.0"})
    assert published.status_code == 201 and published.json()["gate_eval_run_id"] == second["id"]

    compared = client.get(f"/eval-runs/compare?a={first['id']}&b={second['id']}").json()
    flips = {c["case_id"]: c["flipped"] for c in compared["cases"]}
    assert flips == {good["id"]: None, bad["id"]: "fixed"} and "f1.findings" in compared["metrics"]
    listed = client.get(f"/eval-sets/{eval_set['id']}/eval-runs").json()
    assert [r["id"] for r in listed] == [second["id"], first["id"]] and "results" not in listed[0]


def test_version_runs_set_the_baseline(client):
    seed(client)
    eval_set = client.post("/agents/sample.coder/eval-sets", json={"name": "golden"}).json()
    client.post(f"/eval-sets/{eval_set['id']}/cases", json={"input": PAGES, "expected": OFFLINE})
    baseline = eval_run(client, eval_set["id"], version="1.0.0")
    assert baseline["agent_version"] == "1.0.0" and baseline["summary"]["metrics"]["score"] == 1.0
    _gate(client, {"eval_set": "golden"})
    client.post(f"/eval-sets/{eval_set['id']}/cases", json={"input": PAGES, "expected": {"findings": []}})
    eval_run(client, eval_set["id"])
    gate = client.get("/agents/sample.coder/gate").json()
    assert not gate["passed"] and gate["baseline_version"] == "1.0.0" and gate["rows"][0]["baseline"] == 1.0
    frozen = eval_run(client, eval_set["id"], memory_mode="frozen")
    assert frozen["status"] == "succeeded"
    assert client.get("/agents/sample.coder/gate").json() == gate
