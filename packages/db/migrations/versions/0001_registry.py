"""Registry: users, tools, skills, skill versions, agents, drafts, versions and their links.

Published skill versions and agent version definitions are immutable; triggers enforce it
(docs/11-data-model.md#registry). Seeds the phase-1 user `local`.

Revision ID: 0001
Revises: 0000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision: str = "0001"
down_revision: str | None = "0000"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)


def _created_at(name: str = "created_at") -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, TZ, server_default=sa.func.now(), nullable=False)


def _user(name: str) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, sa.ForeignKey("users.id"), nullable=False)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Text, primary_key=True),
        sa.Column("email", sa.Text, unique=True),
        sa.Column("name", sa.Text, nullable=False),
        _created_at(),
    )
    op.create_table(
        "tools",
        sa.Column("name", sa.Text, primary_key=True),
        sa.Column("version", sa.Text, primary_key=True),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("tags", ARRAY(sa.Text), server_default=sa.text("'{}'"), nullable=False),
        sa.Column("side_effects", sa.Text, server_default="none", nullable=False),
        sa.Column("input_schema", JSONB, nullable=False),
        sa.Column("output_schema", JSONB, nullable=False),
        sa.Column("code_hash", sa.Text, nullable=False),
        sa.Column("status", sa.Text, nullable=False),
        _created_at("synced_at"),
        sa.CheckConstraint("side_effects IN ('none', 'external')", name="side_effects"),
        sa.CheckConstraint("status IN ('active', 'deprecated', 'missing')", name="status"),
    )
    for table in ("skills", "agents"):
        op.create_table(
            table,
            sa.Column("id", sa.Text, primary_key=True),
            sa.Column("name", sa.Text, unique=True, nullable=False),
            sa.Column("description", sa.Text, server_default="", nullable=False),
            _user("owner"),
            _created_at(),
            *([sa.Column("archived_at", TZ)] if table == "agents" else []),
        )
    op.create_table(
        "skill_versions",
        sa.Column("id", sa.Text, primary_key=True),
        sa.Column("skill_id", sa.Text, sa.ForeignKey("skills.id"), nullable=False),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("body", sa.Text, nullable=False),
        sa.Column("sha256", sa.Text, nullable=False),
        sa.Column("note", sa.Text),
        _user("created_by"),
        _created_at(),
        sa.Column("published_at", TZ),
        sa.UniqueConstraint("skill_id", "version"),
        sa.CheckConstraint("status IN ('draft', 'published')", name="status"),
        sa.CheckConstraint("version >= 1", name="version_positive"),
        sa.CheckConstraint(
            "(status = 'published') = (published_at IS NOT NULL)", name="published_at_iff_published"
        ),
    )
    op.create_index(
        "uq_skill_versions_one_draft",
        "skill_versions",
        ["skill_id"],
        unique=True,
        postgresql_where=sa.text("status = 'draft'"),
    )
    op.create_table(
        "agent_drafts",
        sa.Column("agent_id", sa.Text, sa.ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("definition", JSONB, nullable=False),
        sa.Column("definition_hash", sa.Text, nullable=False),
        _user("updated_by"),
        _created_at("updated_at"),
        sa.Column("validation", JSONB),
    )
    op.create_table(
        "agent_versions",
        sa.Column("id", sa.Text, primary_key=True),
        sa.Column("agent_id", sa.Text, sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("version", sa.Text, nullable=False),
        sa.Column("definition", JSONB, nullable=False),
        sa.Column("definition_hash", sa.Text, nullable=False),
        sa.Column("status", sa.Text, server_default="published", nullable=False),
        _user("published_by"),
        _created_at("published_at"),
        sa.Column("gate_eval_run_id", sa.Text),
        sa.UniqueConstraint("agent_id", "version"),
        sa.CheckConstraint("status IN ('published', 'deprecated')", name="status"),
    )
    op.create_table(
        "agent_version_tools",
        sa.Column("agent_version_id", sa.Text, sa.ForeignKey("agent_versions.id"), primary_key=True),
        sa.Column("tool_name", sa.Text, primary_key=True),
        sa.Column("tool_version", sa.Text, primary_key=True),
        sa.ForeignKeyConstraint(["tool_name", "tool_version"], ["tools.name", "tools.version"]),
    )
    op.create_index("ix_agent_version_tools_tool", "agent_version_tools", ["tool_name", "tool_version"])
    op.create_table(
        "agent_version_skills",
        sa.Column("agent_version_id", sa.Text, sa.ForeignKey("agent_versions.id"), primary_key=True),
        sa.Column("skill_version_id", sa.Text, sa.ForeignKey("skill_versions.id"), primary_key=True),
    )
    op.create_index("ix_agent_version_skills_skill_version_id", "agent_version_skills", ["skill_version_id"])
    _create_immutability_triggers()
    op.execute("INSERT INTO users (id, name) VALUES ('local', 'Local user')")


def _create_immutability_triggers() -> None:
    op.execute("""
        CREATE FUNCTION refuse_published_skill_version_change() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF OLD.status = 'published' THEN
                RAISE EXCEPTION 'skill version % is published and cannot be changed or deleted', OLD.id
                    USING ERRCODE = 'integrity_constraint_violation';
            END IF;
            RETURN CASE WHEN TG_OP = 'DELETE' THEN OLD ELSE NEW END;
        END $$
    """)
    op.execute("""
        CREATE TRIGGER skill_versions_published_immutable BEFORE UPDATE OR DELETE ON skill_versions
        FOR EACH ROW EXECUTE FUNCTION refuse_published_skill_version_change()
    """)
    op.execute("""
        CREATE FUNCTION refuse_agent_version_change() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP = 'DELETE' OR (NEW.id, NEW.agent_id, NEW.version, NEW.definition, NEW.definition_hash,
                    NEW.published_by, NEW.published_at, NEW.gate_eval_run_id)
                IS DISTINCT FROM (OLD.id, OLD.agent_id, OLD.version, OLD.definition, OLD.definition_hash,
                    OLD.published_by, OLD.published_at, OLD.gate_eval_run_id) THEN
                RAISE EXCEPTION 'agent version % is immutable; only its status may change', OLD.id
                    USING ERRCODE = 'integrity_constraint_violation';
            END IF;
            RETURN NEW;
        END $$
    """)
    op.execute("""
        CREATE TRIGGER agent_versions_immutable BEFORE UPDATE OR DELETE ON agent_versions
        FOR EACH ROW EXECUTE FUNCTION refuse_agent_version_change()
    """)


def downgrade() -> None:
    for table in (
        "agent_version_skills",
        "agent_version_tools",
        "agent_versions",
        "agent_drafts",
        "skill_versions",
        "agents",
        "skills",
        "tools",
        "users",
    ):
        op.drop_table(table)
    op.execute("DROP FUNCTION refuse_agent_version_change()")
    op.execute("DROP FUNCTION refuse_published_skill_version_change()")
