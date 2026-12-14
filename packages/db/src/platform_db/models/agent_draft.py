from typing import Any

from sqlalchemy import ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, UserRef


class AgentDraft(Base):
    """The one editable definition of an agent (contract: agent-definition.schema.json)."""

    __tablename__ = "agent_drafts"

    agent_id: Mapped[str] = mapped_column(Text, ForeignKey("agents.id", ondelete="CASCADE"), primary_key=True)
    definition: Mapped[dict[str, Any]] = mapped_column(JSONB)
    definition_hash: Mapped[str] = mapped_column(Text)
    updated_by: Mapped[UserRef]
    updated_at: Mapped[CreatedAt]
    validation: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    """Save-time validation result: problems per step, shown on the canvas."""
