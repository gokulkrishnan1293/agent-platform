from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt


class ApplicationAgent(Base):
    """An agent linked to an application; owns its memory scope. Pin, mode, policy: from the live version."""

    __tablename__ = "application_agents"
    __table_args__ = (CheckConstraint("memory_mode IN ('on', 'off')", name="memory_mode"),)

    application_id: Mapped[str] = mapped_column(Text, ForeignKey("applications.id"), primary_key=True)
    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id"), primary_key=True)
    pinned_version_id: Mapped[str] = mapped_column(Text, ForeignKey("agent_versions.id"))
    memory_mode: Mapped[str] = mapped_column(Text, server_default="on")
    feedback_policy: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    """feedback.schema.json#/$defs/policy; null keeps the agent-level comparison settings."""
    linked_at: Mapped[CreatedAt]
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
