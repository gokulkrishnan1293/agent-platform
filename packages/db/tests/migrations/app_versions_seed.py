"""A database at migration 0006 with agents and applications, then migrated to head: what 0007 backfills."""

import json
from typing import Any

import pytest
from sqlalchemy import Connection, text

POLICY = {"key": "case_key", "collections": {}}
CODER = {
    "input_schema": {"type": "object", "required": ["pages"], "properties": {"pages": {"type": "array"}}},
    "output_schema": {"type": "object", "properties": {"findings": {"type": "array"}}},
}
READER = {
    "input_schema": {
        "type": "object",
        "required": ["document"],
        "properties": {"document": {"type": "object"}},
    },
    "output_schema": {"type": "object", "properties": {"pages": {"type": "array"}}},
}
LINK = (
    "INSERT INTO application_agents"
    " (application_id, agent_id, pinned_version_id, memory_mode, feedback_policy)"
    " VALUES (:app, :agent, :version, :mode, CAST(:policy AS jsonb))"
)
SEED = [
    (
        "INSERT INTO agents (id, name, owner)"
        " VALUES ('agt_1', 'sample.coder', 'local'), ('agt_2', 'reader', 'local')",
        {},
    ),
    (
        "INSERT INTO agent_versions (id, agent_id, version, definition, definition_hash, published_by)"
        " VALUES ('agv_1', 'agt_1', '1.2.0', CAST(:coder AS jsonb), 'h', 'local'),"
        " ('agv_2', 'agt_2', '2.0.0', CAST(:reader AS jsonb), 'h', 'local')",
        {"coder": json.dumps(CODER), "reader": json.dumps(READER)},
    ),
    (
        "INSERT INTO applications (id, name, description) VALUES ('app_1', 'claims', 'Claims'),"
        " ('app_2', 'empty', NULL), ('app_3', 'both', NULL)",
        {},
    ),
    (
        LINK,
        {"app": "app_1", "agent": "agt_1", "version": "agv_1", "mode": "off", "policy": json.dumps(POLICY)},
    ),
    (LINK, {"app": "app_3", "agent": "agt_1", "version": "agv_1", "mode": "on", "policy": None}),
    (LINK, {"app": "app_3", "agent": "agt_2", "version": "agv_2", "mode": "on", "policy": None}),
]


@pytest.fixture
def conn(migrate: Any) -> Any:
    migrate.to("0006")
    with migrate.engine.connect() as connection:
        for sql, params in SEED:
            connection.execute(text(sql), params)
        connection.commit()
        migrate.to("head")
        yield connection


def live_of(conn: Connection, app: str) -> Any:
    sql = (
        "SELECT v.* FROM applications a"
        " JOIN application_versions v ON v.id = a.live_version_id WHERE a.id = :a"
    )
    return conn.execute(text(sql), {"a": app}).one()


def draft_of(conn: Connection, app: str) -> Any:
    sql = "SELECT definition FROM application_drafts WHERE application_id = :a"
    return conn.execute(text(sql), {"a": app}).scalar()
