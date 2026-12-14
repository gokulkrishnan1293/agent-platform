from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint, Index, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import TextId, Timestamp, UserRef

AGENT_OR_TOOL = (
    "(mode = 'tool_test' AND agent_id IS NULL AND tool_name IS NOT NULL AND tool_version IS NOT NULL)"
    " OR (mode <> 'tool_test' AND agent_id IS NOT NULL AND tool_name IS NULL AND tool_version IS NULL)"
)


class Run(Base):
    """One execution of an agent version, a draft snapshot, or (mode tool_test) one tool (run.schema.json)."""

    __tablename__ = "runs"
    __table_args__ = (
        CheckConstraint("mode IN ('playground', 'application', 'eval', 'tool_test')", name="mode"),
        CheckConstraint("memory_mode IN ('on', 'frozen', 'off')", name="memory_mode"),
        CheckConstraint("status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')", name="status"),
        CheckConstraint(AGENT_OR_TOOL, name="agent_or_tool"),
        ForeignKeyConstraint(["tool_name", "tool_version"], ["tools.name", "tools.version"]),
        Index("ix_runs_application_id_case_key_ended_at", "application_id", "case_key", "ended_at"),
        Index("ix_runs_tool_name_tool_version_queued_at", "tool_name", "tool_version", "queued_at"),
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
    application_id: Mapped[str | None] = mapped_column(Text)
    """Foreign key to applications added in 0005_applications_feedback."""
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
