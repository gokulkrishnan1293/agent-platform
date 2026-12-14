from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Identity, Text
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import CreatedAt, UserRef

ACTIONS = "action IN ('create', 'approve', 'retire', 'edit', 'address')"


class MemoryReview(Base):
    """Audit of a person's action on a memory item."""

    __tablename__ = "memory_reviews"
    __table_args__ = (CheckConstraint(ACTIONS, name="action"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    memory_id: Mapped[str] = mapped_column(Text, ForeignKey("memories.id", ondelete="CASCADE"), index=True)
    action: Mapped[str] = mapped_column(Text)
    by: Mapped[UserRef]
    note: Mapped[str | None] = mapped_column(Text)
    at: Mapped[CreatedAt]
