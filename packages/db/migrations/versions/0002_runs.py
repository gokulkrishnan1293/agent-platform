"""Runs: sessions, runs, run_items, run_events, jobs, blobs; tools.code_changed_at.

Arrives in slice 2 for `tool_test` runs ("Try it") and uploads. A run names an agent, or (tool_test)
a tool at its exact version (docs/08-runs-and-events.md, docs/11-data-model.md#runs-and-events).

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)
EVENT_KINDS = (
    "run_started", "run_finished", "step_started", "step_finished", "model_call", "tool_call",
    "memory_read", "memory_write", "validation", "log", "error",
)  # fmt: skip
AGENT_OR_TOOL = (
    "(mode = 'tool_test' AND agent_id IS NULL AND tool_name IS NOT NULL AND tool_version IS NOT NULL)"
    " OR (mode <> 'tool_test' AND agent_id IS NOT NULL AND tool_name IS NULL AND tool_version IS NULL)"
)


def _now(name: str) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, TZ, server_default=sa.func.now(), nullable=False)


def _text(name: str, *args: object, **kwargs: object) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, *args, **kwargs)


def upgrade() -> None:
    op.add_column("tools", sa.Column("code_changed_at", TZ))
    op.create_table(
        "blobs",
        _text("id", primary_key=True),
        _text("uri", nullable=False),
        _text("sha256", nullable=False),
        sa.Column("size", sa.BigInteger, nullable=False),
        _text("mime", nullable=False),
        _now("created_at"),
        sa.Column("ref_count", sa.Integer, server_default="0", nullable=False),
        sa.CheckConstraint("size >= 0", name="size_non_negative"),
    )
    op.create_table(
        "sessions",
        _text("id", primary_key=True),
        _text("agent_id", sa.ForeignKey("agents.id"), nullable=False),
        _text("created_by", sa.ForeignKey("users.id"), nullable=False),
        _now("started_at"),
        sa.Column("ended_at", TZ),
    )
    _create_runs()
    op.create_table(
        "run_items",
        _text("item_id", primary_key=True),
        _text("run_id", sa.ForeignKey("runs.id"), nullable=False),
        _text("collection", nullable=False),
        sa.Column("index", sa.Integer, nullable=False),
        _text("producer_step", nullable=False),
        sa.Column("item_index", sa.Integer),
        sa.Column("memory_used", ARRAY(sa.Text), server_default=sa.text("'{}'"), nullable=False),
    )
    op.create_index("ix_run_items_run_id", "run_items", ["run_id"])
    _create_run_events()
    op.create_table(
        "jobs",
        _text("id", primary_key=True),
        _text("kind", nullable=False),
        sa.Column("payload", JSONB, nullable=False),
        _text("status", server_default="queued", nullable=False),
        sa.Column("attempts", sa.Integer, server_default="0", nullable=False),
        sa.Column("max_attempts", sa.Integer, server_default="5", nullable=False),
        _now("run_after"),
        _text("locked_by"),
        sa.Column("locked_until", TZ),
        _text("last_error"),
        _now("created_at"),
        sa.CheckConstraint("kind IN ('run', 'feedback', 'eval', 'promotion', 'maintenance')", name="kind"),
        sa.CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed')", name="status"),
    )
    op.create_index("ix_jobs_status_run_after", "jobs", ["status", "run_after"])


def _create_runs() -> None:
    op.create_table(
        "runs",
        _text("id", primary_key=True),
        _text("agent_id", sa.ForeignKey("agents.id")),
        _text("tool_name"),
        _text("tool_version"),
        _text("agent_version_id", sa.ForeignKey("agent_versions.id")),
        _text("definition_hash"),
        sa.Column("definition_snapshot", JSONB),
        _text("mode", nullable=False),
        _text("application_id"),
        _text("case_key"),
        _text("session_id", sa.ForeignKey("sessions.id")),
        _text("memory_mode", nullable=False),
        sa.Column("input", JSONB, nullable=False),
        sa.Column("output", JSONB),
        _text("status", nullable=False),
        sa.Column("error", JSONB),
        sa.Column("usage", JSONB),
        _text("created_by", sa.ForeignKey("users.id"), nullable=False),
        _now("queued_at"),
        sa.Column("started_at", TZ),
        sa.Column("ended_at", TZ),
        sa.ForeignKeyConstraint(["tool_name", "tool_version"], ["tools.name", "tools.version"]),
        sa.CheckConstraint("mode IN ('playground', 'application', 'eval', 'tool_test')", name="mode"),
        sa.CheckConstraint("memory_mode IN ('on', 'frozen', 'off')", name="memory_mode"),
        sa.CheckConstraint(
            "status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')", name="status"
        ),
        sa.CheckConstraint(AGENT_OR_TOOL, name="agent_or_tool"),
    )
    op.create_index(
        "ix_runs_application_id_case_key_ended_at", "runs", ["application_id", "case_key", "ended_at"]
    )
    op.create_index(
        "ix_runs_tool_name_tool_version_queued_at", "runs", ["tool_name", "tool_version", "queued_at"]
    )


def _create_run_events() -> None:
    op.create_table(
        "run_events",
        _text("id", primary_key=True),
        _text("run_id", sa.ForeignKey("runs.id"), nullable=False),
        sa.Column("seq", sa.Integer, nullable=False),
        _text("parent_id"),
        _text("step_id"),
        sa.Column("item_index", sa.Integer),
        _text("kind", nullable=False),
        _now("ts"),
        sa.Column("duration_ms", sa.Integer),
        sa.Column("data", JSONB, nullable=False),
        _text("blob_ref", sa.ForeignKey("blobs.id")),
        _text("blob_sha256"),
        sa.UniqueConstraint("run_id", "seq"),
        sa.CheckConstraint(f"kind IN ({', '.join(repr(k) for k in EVENT_KINDS)})", name="kind"),
        sa.CheckConstraint("seq >= 1", name="seq_positive"),
    )
    op.create_index(
        "ix_run_events_tool_call_tool_ts",
        "run_events",
        [sa.text("(data ->> 'tool')"), "ts"],
        postgresql_where=sa.text("kind = 'tool_call'"),
    )


def downgrade() -> None:
    for table in ("jobs", "run_events", "run_items", "runs", "sessions", "blobs"):
        op.drop_table(table)
    op.drop_column("tools", "code_changed_at")
