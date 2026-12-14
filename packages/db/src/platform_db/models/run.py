from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import TextId, Timestamp, UserRef

RUN_KIND = (
    "(mode = 'tool_test' AND agent_id IS NULL AND application_version_id IS NULL"
    " AND tool_name IS NOT NULL AND tool_version IS NOT NULL)"
    " OR (mode <> 'tool_test' AND agent_id IS NOT NULL AND tool_name IS NULL AND tool_version IS NULL)"
    " OR (mode = 'application' AND agent_id IS NULL AND tool_name IS NULL AND tool_version IS NULL"
    " AND application_version_id IS NOT NULL AND case_key IS NOT NULL AND parent_run_id IS NULL)"
)
"""An agent run, a tool_test run, or a workflow run (an application version with no agent)."""


class Run(Base):
    """One execution of an agent version or draft snapshot, a workflow, or one tool (run.schema.json)."""

    __tablename__ = "runs"
    __table_args__ = (
        CheckConstraint("mode IN ('playground', 'application', 'eval', 'tool_test')", name="mode"),
        CheckConstraint("memory_mode IN ('on', 'frozen', 'off')", name="memory_mode"),
        CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')", name="status"),
        CheckConstraint(RUN_KIND, name="run_kind"),
        CheckConstraint("(parent_run_id IS NULL) = (parent_step_id IS NULL)", name="parent_step"),
        ForeignKeyConstraint(["tool_name", "tool_version"], ["tools.name", "tools.version"]),
        Index("ix_runs_application_id_case_key_ended_at", "application_id", "case_key", "ended_at"),
        Index("ix_runs_tool_name_tool_version_queued_at", "tool_name", "tool_version", "queued_at"),
        Index("ix_runs_parent_run_id", "parent_run_id"),
    )

    id: Mapped[TextId]
    agent_id: Mapped[str | None] = mapped_column(Text, ForeignKey("agents.id"))
    tool_name: Mapped[str | None] = mapped_column(Text)
    tool_version: Mapped[str | None] = mapped_column(Text)
    agent_version_id: Mapped[str | None] = mapped_column(Text, ForeignKey("agent_versions.id"))
    """Null for draft runs, which carry `definition_snapshot` instead."""
    definition_hash: Mapped[str | None] = mapped_column(Text)
    definition_snapshot: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    mode: Mapped[str] = mapped_column(Text)
    application_id: Mapped[str | None] = mapped_column(Text, ForeignKey("applications.id"))
    application_version_id: Mapped[str | None] = mapped_column(Text, ForeignKey("application_versions.id"))
    """Workflow runs, and agent runs started through an application."""
    parent_run_id: Mapped[str | None] = mapped_column(Text, ForeignKey("runs.id"))
    """Child runs: the workflow run that started them."""
    parent_step_id: Mapped[str | None] = mapped_column(Text)
    item_index: Mapped[int | None] = mapped_column(Integer)
    """Child runs of a for_each step: the element's position."""
    case_key: Mapped[str | None] = mapped_column(Text)
    session_id: Mapped[str | None] = mapped_column(Text, ForeignKey("sessions.id"))
    memory_mode: Mapped[str] = mapped_column(Text)
    input: Mapped[dict[str, Any]] = mapped_column(JSONB)
    output: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(Text)
    error: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    usage: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_by: Mapped[UserRef]
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    started_at: Mapped[Timestamp | None]
    ended_at: Mapped[Timestamp | None]
