"""The slice 11 check through a local API: an agent writes a lesson with `remember`, three cases make it
active, and a later run finds it with `recall_memory` and cites it. Uses a new agent each time, copied from
sample.coder with both memory tools on and nothing preloaded. Run playground_demo.py first; needs the API and
a worker."""

import time
import uuid

import httpx

SOURCE = "sample.coder"


def wait(api: httpx.Client, run_id: str) -> dict:
    for _ in range(120):
        run = api.get(f"/runs/{run_id}").raise_for_status().json()
        if run["status"] not in ("queued", "running"):
            return run
        time.sleep(0.5)
    raise TimeoutError(f"run {run_id} did not finish; is the worker running?")


def create(api: httpx.Client) -> str:
    name = f"demo.tools_{uuid.uuid4().hex[:6]}"
    definition = api.get(f"/agents/{SOURCE}/versions/1.0.0").raise_for_status().json()["definition"]
    definition = {k: v for k, v in definition.items() if k not in ("name", "version")}
    definition["memory"] = {
        "max_items": 0,
        "recall_tool": {"enabled": True},
        "remember_tool": {"enabled": True},
    }
    api.post("/agents", json={"name": name, "description": "Memory tools demo"}).raise_for_status()
    api.put(f"/agents/{name}/draft", json={"definition": definition}).raise_for_status()
    api.post(f"/agents/{name}/draft/publish", json={"version": "1.0.0", "ungated": True}).raise_for_status()
    return name


def run(api: httpx.Client, agent: str, text: str) -> tuple[dict, list[dict]]:
    body = {"agent": agent, "version": "1.0.0", "input": {"pages": [{"page": 1, "text": text}]}}
    done = wait(api, api.post("/runs", json=body).raise_for_status().json()["run_id"])
    assert done["status"] == "succeeded", done.get("error")
    events = api.get(f"/runs/{done['id']}/events?after=0").raise_for_status().json()
    return done, [e["data"] for e in events if e["kind"] in ("memory_read", "memory_write")]


def remembered(events: list[dict]) -> str:
    data = next(e for e in events if e.get("source") == "remember")
    return data["result"] + (f" ({data['reason']})" if data.get("reason") else "")


def main(api: httpx.Client) -> None:
    agent = create(api)
    print(f"agent {agent}")
    for text in ("Chest pain 1", "Chest pain 1", "Chest pain 2", "Chest pain 3"):
        _, events = run(api, agent, text)
        print(f"{text!r}: remember → {remembered(events)}")
    (lesson,) = api.get(f"/agents/{agent}/memory", params={"written_by": "agent"}).json()
    print(f"lesson {lesson['id']}: {lesson['status']}, {lesson['case_count']} cases, {lesson['text']!r}")
    assert lesson["status"] == "active" and lesson["case_count"] == 3
    done, events = run(api, agent, "Chest pain 4")
    found = next(e for e in events if e.get("source") == "recall_memory")
    print(f"recall {found['query']!r} → {[i['memory_id'] for i in found['items']]}")
    print(f"cited {done['items'][0]['memory_used']}; remember → {remembered(events)}")
    assert lesson["id"] in done["items"][0]["memory_used"]
    print("slice 11 check passed")


if __name__ == "__main__":
    with httpx.Client(base_url="http://localhost:8000") as client:
        main(client)
