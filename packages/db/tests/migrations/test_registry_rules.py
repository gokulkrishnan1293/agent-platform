"""Rules the registry schema enforces itself: immutability triggers, one draft per skill, the seeded user."""

from typing import Any

import pytest
from sqlalchemy import Connection, text
from sqlalchemy.exc import IntegrityError

pytestmark = pytest.mark.db

SKILL_VERSION = (
    "INSERT INTO skill_versions (id, skill_id, version, status, body, sha256, created_by, published_at)"
    " VALUES (:id, 'skl_1', :version, :status, 'body', 'x', 'local', :published_at)"
)


@pytest.fixture
def conn(migrate: Any) -> Any:
    migrate.to("head")
    with migrate.engine.connect() as connection:
        connection.execute(text("INSERT INTO skills (id, name, owner) VALUES ('skl_1', 'demo', 'local')"))
        connection.execute(text("INSERT INTO agents (id, name, owner) VALUES ('agt_1', 'demo', 'local')"))
        connection.commit()
        yield connection


def _refused(conn: Connection, sql: str, **params: Any) -> None:
    with pytest.raises(IntegrityError):
        conn.execute(text(sql), params)
    conn.rollback()


def test_local_user_is_seeded(conn: Connection) -> None:
    assert conn.execute(text("SELECT name FROM users WHERE id = 'local'")).scalar() == "Local user"


def test_draft_skill_version_can_be_edited_then_published(conn: Connection) -> None:
    conn.execute(text(SKILL_VERSION), {"id": "skv_1", "version": 1, "status": "draft", "published_at": None})
    conn.execute(text("UPDATE skill_versions SET body = 'edited' WHERE id = 'skv_1'"))
    conn.execute(
        text("UPDATE skill_versions SET status = 'published', published_at = now() WHERE id = 'skv_1'")
    )
    conn.commit()
    _refused(conn, "UPDATE skill_versions SET body = 'changed' WHERE id = 'skv_1'")
    _refused(conn, "DELETE FROM skill_versions WHERE id = 'skv_1'")


def test_at_most_one_draft_per_skill(conn: Connection) -> None:
    conn.execute(text(SKILL_VERSION), {"id": "skv_1", "version": 1, "status": "draft", "published_at": None})
    conn.commit()
    _refused(conn, SKILL_VERSION, id="skv_2", version=2, status="draft", published_at=None)


def test_published_skill_version_needs_published_at(conn: Connection) -> None:
    _refused(conn, SKILL_VERSION, id="skv_1", version=1, status="published", published_at=None)


def test_agent_version_only_status_may_change(conn: Connection) -> None:
    conn.execute(
        text(
            "INSERT INTO agent_versions (id, agent_id, version, definition, definition_hash, published_by)"
            " VALUES ('agv_1', 'agt_1', '1.0.0', '{\"steps\": []}', 'h', 'local')"
        )
    )
    conn.execute(text("UPDATE agent_versions SET status = 'deprecated' WHERE id = 'agv_1'"))
    conn.commit()
    _refused(conn, "UPDATE agent_versions SET definition = '{}' WHERE id = 'agv_1'")
    _refused(conn, "UPDATE agent_versions SET version = '1.0.1' WHERE id = 'agv_1'")
    _refused(conn, "UPDATE agent_versions SET note = 'rewritten' WHERE id = 'agv_1'")
    _refused(conn, "DELETE FROM agent_versions WHERE id = 'agv_1'")


def test_agent_version_tools_must_reference_a_synced_tool(conn: Connection) -> None:
    _refused(
        conn,
        "INSERT INTO agent_version_tools (agent_version_id, tool_name, tool_version)"
        " VALUES ('agv_1', 'read_page', '1.0.0')",
    )
