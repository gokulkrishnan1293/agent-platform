from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, UserRef


class ApplicationVersion(Base):
    """A published, immutable application definition. A trigger lets only `status` change, refuses deletes."""

    __tablename__ = "application_versions"
    __table_args__ = (
        UniqueConstraint("application_id", "version"),
        CheckConstraint("status IN ('published', 'deprecated')", name="status"),
    )

    id: Mapped[TextId]
    application_id: Mapped[str] = mapped_column(Text, ForeignKey("applications.id"))
    version: Mapped[str] = mapped_column(Text)
    """Semver."""
    definition: Mapped[dict[str, Any]] = mapped_column(JSONB)
    """Linked agents with exact pins, and the workflow."""
    definition_hash: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default="published")
    note: Mapped[str | None] = mapped_column(Text)
    published_by: Mapped[UserRef]
    published_at: Mapped[CreatedAt]
