"""What the demo builds: the sample agents, a copy, and two workflows of existing tools and agents."""

from pathlib import Path

import httpx

from scripts.playground_demo import seed

CODER, AUDITOR = "sample.coder", "sample.auditor"
SAMPLE = Path(__file__).resolve().parents[2] / "data" / "samples" / "er-record-sample.pdf"
POLICY = {
    "key": "case_key",
    "mapper": {"name": "sample_final_to_findings", "version": "1"},
    "collections": {"findings": {"match": ["code"], "compare": {"evidence": "exact"}}},
}
FINDINGS = {"type": "array", "items": {"type": "object"}}
DOCUMENT = {"type": "object", "properties": {"blob_id": {"type": "string"}, "sha256": {"type": "string"}}}


def agents(api: httpx.Client) -> None:
    """sample.reader and sample.coder, and sample.auditor: a published copy of the coder."""
    seed(api)
    api.post(f"/agents/{CODER}/copy", json={"name": AUDITOR}).raise_for_status()
    api.post(
        f"/agents/{AUDITOR}/draft/publish", json={"version": "1.0.0", "ungated": True}
    ).raise_for_status()


def _agent(step_id: str, agent: str, **fields) -> dict:
    return {"id": step_id, "type": "agent", "agent": {"name": agent, "version": "1.0.0"}} | fields


def parallel() -> dict:
    """Split the PDF and read every page (tool steps), then the coder and the auditor in parallel."""
    read = {"document_id": "$steps.split.document_id", "page": "$item.page"}
    steps = [
        {"id": "split", "type": "tool", "tool": {"name": "split_document", "version": "1"}},
        {
            "id": "read",
            "type": "tool",
            "tool": {"name": "read_page", "version": "1"},
            "for_each": "$steps.split.pages",
        },
        _agent("code", CODER, after=["read"], inputs={"pages": "$steps.read"}, feedback_policy=POLICY),
        _agent("audit", AUDITOR, after=["read"], inputs={"pages": "$steps.read"}),
    ]
    steps[0]["inputs"], steps[1]["inputs"] = {"document": "$input.document"}, read
    return {
        "input_schema": {"type": "object", "properties": {"document": DOCUMENT}, "required": ["document"]},
        "output_schema": {"type": "object", "properties": {"codes": FINDINGS, "audit": FINDINGS}},
        "steps": steps,
        "output": {"codes": "$steps.code.findings", "audit": "$steps.audit.findings"},
    }


def batch() -> dict:
    """The coder once per case, one at a time: long enough to kill a worker between two child runs."""
    cases = {"type": "array", "items": {"type": "object", "properties": {"pages": FINDINGS}}}
    step = _agent("code", CODER, for_each="$input.cases", max_concurrency=1, inputs={"pages": "$item.pages"})
    return {
        "input_schema": {"type": "object", "properties": {"cases": cases}},
        "output_schema": {"type": "object", "properties": {"results": {"type": "array"}}},
        "steps": [step],
        "output": {"results": "$steps.code"},
    }


def application(api: httpx.Client, name: str, definition: dict) -> None:
    api.post("/applications", json={"name": name}).raise_for_status()
    save(api, name, definition)


def save(api: httpx.Client, name: str, definition: dict) -> None:
    saved = api.put(f"/applications/{name}/draft", json={"definition": definition}).raise_for_status().json()
    if problems := saved["validation"]["problems"]:
        raise SystemExit(f"{name} draft has problems: {problems}")


def publish(api: httpx.Client, name: str) -> str:
    version = api.get(f"/applications/{name}/draft/changes").raise_for_status().json()["proposed_version"]
    body = {"version": version, "ungated": True, "note": "workflow demo"}
    api.post(f"/applications/{name}/draft/publish", json=body).raise_for_status()
    return version


def upload(api: httpx.Client) -> dict:
    return api.post("/blobs", files={"file": ("sample.pdf", SAMPLE.read_bytes())}).raise_for_status().json()
