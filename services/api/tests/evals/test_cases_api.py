"""Eval sets and cases: scoring checks, JSONL uploads, revisions, archiving, saving a playground run."""

import json

import pytest

from scripts.playground_demo import seed

from .support import OFFLINE, PAGES, drain

pytestmark = pytest.mark.db


def _jsonl(*rows):
    return {"file": ("cases.jsonl", "\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows))}


def test_sets_and_cases(client):
    seed(client)
    bad_scoring = {"name": "golden", "scoring": {"fields": {"x": "fuzzy"}}}
    assert (
        client.post("/agents/sample.coder/eval-sets", json=bad_scoring).json()["error"]["code"]
        == "invalid_scoring"
    )
    eval_set = client.post("/agents/sample.coder/eval-sets", json={"name": "golden"}).json()
    assert client.post("/agents/sample.coder/eval-sets", json={"name": "golden"}).status_code == 409
    cases = f"/eval-sets/{eval_set['id']}/cases"

    wrong = client.post(cases, json={"input": {"pages": "no"}, "expected": {}}).json()["error"]
    assert wrong["code"] == "invalid_case" and wrong["details"][0]["message"].startswith("input $.pages")
    partial = {"findings": [{"code": "R07.9"}]}
    upload = client.post(
        cases,
        files=_jsonl(
            {"input": PAGES, "expected": partial, "tags": ["a"]}, "", {"input": PAGES, "expected": OFFLINE}
        ),
    )
    assert upload.status_code == 201 and {c["source"] for c in upload.json()} == {"upload"}
    broken = client.post(cases, files=_jsonl({"input": PAGES, "expected": OFFLINE}, "{not json")).json()[
        "error"
    ]
    assert broken["code"] == "invalid_upload" and broken["details"][0]["line"] == 2
    assert len(client.get(cases).json()) == 2

    first = upload.json()[0]
    revised = client.put(f"/eval-cases/{first['id']}", json={"input": PAGES, "expected": OFFLINE}).json()
    assert revised["revision"] == 2 and revised["source"] == "upload"
    assert client.delete(f"/eval-cases/{first['id']}").status_code == 204
    assert [c["id"] for c in client.get(cases).json()] == [upload.json()[1]["id"]]
    assert client.put(f"/eval-cases/{first['id']}", json={"input": PAGES, "expected": {}}).status_code == 404

    updated = client.put(
        f"/eval-sets/{eval_set['id']}", json={"scoring": {"fields": {"findings": "set"}}}
    ).json()
    assert updated["scoring"] == {"fields": {"findings": "set"}} and updated["cases"] == 1
    assert [s["name"] for s in client.get("/agents/sample.coder/eval-sets").json()] == ["golden"]


def test_playground_run_to_case(client):
    seed(client)
    eval_set = client.post("/agents/sample.coder/eval-sets", json={"name": "golden"}).json()
    other = client.post("/agents/sample.reader/eval-sets", json={"name": "golden"}).json()
    run_id = client.post("/runs", json={"agent": "sample.coder", "input": PAGES}).json()["run_id"]
    assert client.post(f"/runs/{run_id}/to-eval-case", json={"eval_set": eval_set["id"]}).status_code == 422
    drain(client)
    assert client.post(f"/runs/{run_id}/to-eval-case", json={"eval_set": other["id"]}).status_code == 422
    corrected = {"findings": [{"code": "R07.9", "evidence": "Chest pain"}]}
    body = {"eval_set": eval_set["id"], "expected": corrected, "tags": ["corrected"]}
    case = client.post(f"/runs/{run_id}/to-eval-case", json=body).json()
    assert (case["source"], case["source_ref"], case["expected"]) == ("playground", run_id, corrected)
    assert case["input"] == PAGES
