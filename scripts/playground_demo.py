"""Create two new sample agents against a local API. Never overwrite an existing agent."""

import httpx


def obj(**fields):
    return {"type": "object", "properties": fields, "required": list(fields)}


TEXT = {"type": "string"}
PAGE = obj(page={"type": "integer"}, text=TEXT)
PAGES = {"type": "array", "items": PAGE}
READER = obj(pages=PAGES)
CODE = obj(code=TEXT, evidence=TEXT)
CODER = obj(findings={"type": "array", "items": CODE, "minItems": 1})
SKILLS = {
    "sample.extract": "Call read_page with the page number and document id. Return its page and text.",
    "sample.collect": "Return all supplied pages in their original order.",
    "sample.classify": "Assign section codes to the pages and quote evidence.",
}


def agent_step(name, inputs, output, **extra):
    return dict(
        id=name,
        type="agent",
        skill=dict(name=f"sample.{name}", version=1),
        inputs=inputs,
        output_schema=output,
        **extra,
    )


def definitions():
    reader = [
        dict(
            id="split",
            type="tool",
            tool=dict(name="split_document", version="1"),
            inputs={"document": "$input.document"},
        ),
        agent_step(
            "extract",
            {"page": "$item.page", "document_id": "$steps.split.document_id"},
            PAGE,
            for_each="$steps.split.pages",
            tools=[dict(name="read_page", version="1")],
        ),
        agent_step("collect", {"pages": "$steps.extract"}, READER),
    ]
    coder = [agent_step("classify", {"pages": "$input.pages"}, CODER)]
    for name, inputs, output, steps, key, label in [
        ("sample.reader", obj(document=obj(blob_id=TEXT, sha256=TEXT)), READER, reader, "pages", "page"),
        ("sample.coder", READER, CODER, coder, "findings", "code"),
    ]:
        schema = output | {"x-item-collections": {key: dict(path=key, label=label)}}
        yield (
            name,
            dict(input_schema=inputs, output_schema=schema, steps=steps, model={"name": "offline-demo"}),
        )


def seed(client):
    for name, body in SKILLS.items():
        client.post("/skills", json=dict(name=name, body=body)).raise_for_status()
        client.post(f"/skills/{name}/draft/publish", json={}).raise_for_status()
    for name, definition in definitions():
        description = (
            "Read a PDF and return one text record per page."
            if name == "sample.reader"
            else "Classify sections in reader output and return supporting quotes."
        )
        definition["description"] = description
        client.post("/agents", json={"name": name, "description": description}).raise_for_status()
        client.put(f"/agents/{name}/draft", json={"definition": definition}).raise_for_status()
        publish = {"version": "1.0.0", "ungated": True}
        client.post(f"/agents/{name}/draft/publish", json=publish).raise_for_status()


if __name__ == "__main__":
    with httpx.Client(base_url="http://localhost:8000") as api:
        seed(api)
