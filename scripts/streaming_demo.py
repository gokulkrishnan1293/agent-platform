"""The slice 10 check through a local API, as a consuming system would see it.

A workflow runs a reasoning copy of sample.coder once per case, and its SSE stream carries the child runs'
deltas (reasoning, text, submit_output arguments as they form), then the validated output. Run
playground_demo.py first; needs the API and a worker.

Fake model calls finish at once, so the workflow runs 20 cases to give the stream time to connect."""

import contextlib
import json
import uuid
from collections import defaultdict

import httpx

SOURCE = "sample.coder"
CASES = 20


def create_agent(api: httpx.Client) -> str:
    name = f"demo.reasoning_{uuid.uuid4().hex[:6]}"
    definition = api.get(f"/agents/{SOURCE}/versions/1.0.0").raise_for_status().json()["definition"]
    definition = {k: v for k, v in definition.items() if k not in ("name", "version")}
    model = {k: v for k, v in definition["model"].items() if k != "temperature"}
    definition["model"] = model | {"reasoning": {"effort": "medium"}}
    api.post("/agents", json={"name": name, "description": "Reasoning demo"}).raise_for_status()
    saved = api.put(f"/agents/{name}/draft", json={"definition": definition}).raise_for_status().json()
    assert not saved["validation"]["problems"], saved["validation"]
    api.post(f"/agents/{name}/draft/publish", json={"version": "1.0.0", "ungated": True}).raise_for_status()
    return name


def create_application(api: httpx.Client, agent: str) -> str:
    name = f"demo_stream_{uuid.uuid4().hex[:6]}"
    pages = {"type": "array", "items": {"type": "object"}}
    cases = {"type": "array", "items": {"type": "object", "properties": {"pages": pages}}}
    step = {"id": "code", "type": "agent", "agent": {"name": agent, "version": "1.0.0"}}
    step |= {"for_each": "$input.cases", "inputs": {"pages": "$item.pages"}}
    definition = {
        "input_schema": {"type": "object", "properties": {"cases": cases}},
        "output_schema": {"type": "object", "properties": {"results": {"type": "array"}}},
        "steps": [step],
        "output": {"results": "$steps.code"},
    }
    api.post("/applications", json={"name": name}).raise_for_status()
    api.put(f"/applications/{name}/draft", json={"definition": definition}).raise_for_status()
    body = {"version": "0.1.0", "ungated": True}
    api.post(f"/applications/{name}/draft/publish", json=body).raise_for_status()
    return name


def read_stream(api: httpx.Client, run_id: str) -> tuple[list[dict], bool]:
    """Deltas in arrival order, and whether any arrived after run_finished."""
    deltas: list[dict] = []
    finished = late = False
    with api.stream("GET", f"/runs/{run_id}/events", timeout=120) as response:
        kind = ""
        for line in response.iter_lines():
            if line.startswith("event: "):
                kind = line[7:]
                finished = finished or kind == "run_finished"
            elif line.startswith("data: ") and kind == "delta":
                deltas.append(json.loads(line[6:]))
                late = late or finished
            if kind == "done":
                break
    return deltas, late


def main(api: httpx.Client) -> None:
    app = create_application(api, create_agent(api))
    cases = [{"pages": [{"page": 1, "text": f"Chest pain {i}"}]} for i in range(CASES)]
    body = {"case_key": f"S-{uuid.uuid4().hex[:6]}", "input": {"cases": cases}}
    run_id = api.post(f"/applications/{app}/runs", json=body).raise_for_status().json()["run_id"]
    deltas, late = read_stream(api, run_id)
    done = api.get(f"/runs/{run_id}").raise_for_status().json()
    assert done["status"] == "succeeded", done.get("error")
    texts: dict[tuple[str, str], str] = defaultdict(str)
    for delta in deltas:
        for part in delta["parts"]:
            texts[(delta["run_id"], part["type"] if part["type"] != "tool_args" else part["tool"])] += part[
                "text"
            ]
    children = {c["run_id"] for c in done["children"]}
    seen = {d["run_id"] for d in deltas}
    print(f"{len(deltas)} deltas from {len(seen)} of {len(children)} child runs")
    print(f"none after run_finished: {not late}")
    assert seen and seen <= children and not late
    matched = 0
    for child in sorted(seen):
        output = api.get(f"/runs/{child}").raise_for_status().json()["output"]
        with contextlib.suppress(json.JSONDecodeError):  # the stream joined after this call began
            matched += json.loads(texts[(child, "submit_output")]) == output
    sample = sorted(seen)[-1]
    print(f"reasoning of {sample}: {texts[(sample, 'reasoning')]!r}")
    print(f"submit_output arguments matched the validated output for {matched} child runs")
    assert matched, "no child run streamed whole"
    print(f"validated output: {len(done['output']['results'])} results")
    print("slice 10 check passed")


if __name__ == "__main__":
    with httpx.Client(base_url="http://localhost:8000") as client:
        main(client)
