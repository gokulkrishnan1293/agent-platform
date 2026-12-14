"""The slice 2 check end to end: tools synced at startup appear in the catalog and can be tried."""

import hashlib

import pytest
from fastapi.testclient import TestClient

from ..conftest import SAMPLE

pytestmark = pytest.mark.db


def _upload(client: TestClient) -> dict[str, object]:
    response = client.post("/blobs", files={"file": ("sample.pdf", SAMPLE.read_bytes(), "application/pdf")})
    assert response.status_code == 201
    body = response.json()
    assert body["sha256"] == hashlib.sha256(SAMPLE.read_bytes()).hexdigest()
    return {"blob_id": body["blob_id"], "sha256": body["sha256"]}


def test_catalog_lists_synced_tools(client: TestClient) -> None:
    names = [row["name"] for row in client.get("/tools").json()]
    assert names == ["read_page", "read_page_map", "sample_final_to_findings", "split_document"]
    detail = client.get("/tools/read_page_map").json()
    assert detail["versions"][0]["input_schema"]["required"] == ["document_id"]
    assert client.get("/tools/nope").json()["error"]["code"] == "tool_not_found"


def test_try_split_then_read_is_recorded(client: TestClient) -> None:
    split = client.post("/tools/split_document/1.0.0/test", json={"input": {"document": _upload(client)}})
    assert split.status_code == 200 and split.json()["status"] == "succeeded"
    document_id = split.json()["output"]["document_id"]
    page_map = client.post(
        "/tools/read_page_map/1.0.0/test", json={"input": {"document_id": document_id, "term": "troponin"}}
    ).json()
    assert page_map["output"]["term_pages"] == [3, 4, 5]
    calls = client.get("/tools/split_document").json()["recent_calls"]
    assert [(c["run_id"], c["status"], c["mode"]) for c in calls] == [
        (split.json()["run_id"], "ok", "tool_test")
    ]
    catalog = {row["name"]: row for row in client.get("/tools").json()}
    assert catalog["split_document"]["metrics"]["calls_7d"] == 1


def test_failed_try_is_a_failed_run(client: TestClient) -> None:
    bad = client.post("/tools/read_page/1.0.0/test", json={"input": {"page": 0}}).json()
    assert bad["status"] == "failed" and bad["error"]["code"] == "invalid_input"
    assert bad["error"]["details"]
    unknown = client.post("/tools/read_page/9.0.0/test", json={"input": {}})
    assert unknown.status_code == 404
