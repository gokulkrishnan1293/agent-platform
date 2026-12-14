from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import Timestamp


class Episode(Base):
    """Review state of an episode; extends `memories` where kind is `episode`."""

    __tablename__ = "episodes"
    __table_args__ = (
        CheckConstraint(
            "review_status IN ('awaiting_feedback', 'reviewed', 'unreviewed')", name="review_status"
        ),
    )

    memory_id: Mapped[str] = mapped_column(
        Text, ForeignKey("memories.id", ondelete="CASCADE"), primary_key=True
    )
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"), unique=True)
    case_key: Mapped[str | None] = mapped_column(Text)
    review_status: Mapped[str] = mapped_column(Text, server_default="awaiting_feedback")
    review_due_at: Mapped[Timestamp | None]
    outcome_counts: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
