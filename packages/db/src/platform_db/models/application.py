from sqlalchemy import CheckConstraint, ForeignKey, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, TextId, Timestamp


class Application(Base):
    """A consumer of agents. What is not versioned; the rest is in its draft and versions."""

    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'paused')", name="status"),
        Index("uq_applications_name", "name", unique=True, postgresql_where=text("archived_at IS NULL")),
    )

    id: Mapped[TextId]
    name: Mapped[str] = mapped_column(Text)
    """Unique among applications not archived."""
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, server_default="active")
    live_version_id: Mapped[str | None] = mapped_column(
        Text, ForeignKey("application_versions.id", use_alter=True)
    )
    """The version runs use; null until the first publish."""
    created_at: Mapped[CreatedAt]
    archived_at: Mapped[Timestamp | None]
    """Set by delete; archived applications leave every lookup by name."""
