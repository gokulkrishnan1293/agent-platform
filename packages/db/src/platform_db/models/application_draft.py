from typing import Any

from sqlalchemy import ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, UserRef


class ApplicationDraft(Base):
    """The one editable definition of an application (contract: application-definition.schema.json)."""

    __tablename__ = "application_drafts"

    application_id: Mapped[str] = mapped_column(
        Text, ForeignKey("applications.id", ondelete="CASCADE"), primary_key=True
    )
    definition: Mapped[dict[str, Any]] = mapped_column(JSONB)
    definition_hash: Mapped[str] = mapped_column(Text)
    updated_by: Mapped[UserRef]
    updated_at: Mapped[CreatedAt]
    validation: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    """Save-time validation result: problems per step, shown on the workflow canvas."""
