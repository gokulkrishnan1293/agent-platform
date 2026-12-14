"""For migration 0007: the backfill that gives existing applications a draft and a live 0.1.0."""

import json
import re
from typing import Any

from sqlalchemy import Connection, text

from platform_core.authoring.publishing.definition_hash import definition_hash
from platform_core.ids import IdPrefix, new_id
from platform_db.migration_steps.application_versions_sql import INSERT_DRAFT, INSERT_VERSION, LINKS

NOTE = "Created from the application's pinned agents when application versions were added."
EMPTY_OBJECT = {"type": "object", "properties": {}}
FIELD = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def backfill_versions(conn: Connection) -> None:
    """Gives every application a draft; one with pinned agents also a live 0.1.0 that runs them."""
    links = conn.execute(text(LINKS)).all()
    for row in conn.execute(text("SELECT id, name, description FROM applications")).all():
        own = [link for link in links if link.application_id == row.id]
        described = {"description": row.description} if row.description else {}
        base = {"name": row.name, **described}
        if not own:
            empty = base | {"input_schema": EMPTY_OBJECT, "output_schema": EMPTY_OBJECT, "steps": []}
            conn.execute(text(INSERT_DRAFT), {"app": row.id} | _with_hash(empty | {"version": "draft"}))
            continue
        workflow = base | workflow_of(own)
        version_id = new_id(IdPrefix.APPLICATION_VERSION)
        stored = {"id": version_id, "app": row.id, "note": NOTE}
        conn.execute(text(INSERT_VERSION), stored | _with_hash(workflow | {"version": "0.1.0"}))
        conn.execute(text(INSERT_DRAFT), {"app": row.id} | _with_hash(workflow | {"version": "draft"}))
        live = text("UPDATE applications SET live_version_id = :version WHERE id = :app")
        conn.execute(live, {"version": version_id, "app": row.id})


def workflow_of(links: list[Any]) -> dict[str, Any]:
    """One agent step per pinned agent, all starting with the run; contracts and output from the agents'."""
    steps = [_step(link) for link in links]
    if len(links) == 1:
        contracts = links[0].definition
        return {
            "input_schema": contracts["input_schema"],
            "output_schema": contracts["output_schema"],
            "steps": steps,
        }
    properties: dict[str, Any] = {}
    required: list[str] = []
    for link in links:
        schema = link.definition["input_schema"]
        properties = (schema.get("properties") or {}) | properties
        required += [name for name in schema.get("required") or [] if name not in required]
    outputs = {step["id"]: link.definition["output_schema"] for step, link in zip(steps, links, strict=True)}
    return {
        "input_schema": {"type": "object", "properties": properties, "required": required},
        "output_schema": {"type": "object", "properties": outputs},
        "steps": steps,
        "output": {step["id"]: f"$steps.{step['id']}" for step in steps},
    }


def _step(link: Any) -> dict[str, Any]:
    fields = link.definition["input_schema"].get("properties") or {}
    step: dict[str, Any] = {
        "id": link.name.replace(".", "_"),
        "type": "agent",
        "agent": {"name": link.name, "version": link.version},
        "after": [],
        "inputs": {name: f"$input.{name}" for name in fields if FIELD.match(name)},
        "memory_mode": link.memory_mode,
    }
    return step | ({"feedback_policy": link.feedback_policy} if link.feedback_policy is not None else {})


def _with_hash(definition: dict[str, Any]) -> dict[str, str]:
    return {"definition": json.dumps(definition), "hash": definition_hash(definition)}
