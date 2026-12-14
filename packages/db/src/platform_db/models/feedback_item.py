from typing import Any

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Identity, Text, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base

OUTCOMES = "outcome IN ('confirmed', 'corrected', 'extra', 'missed')"


class FeedbackItem(Base):
    """What one feedback revision said about one output item (or a missed one)."""

    __tablename__ = "feedback_items"
    __table_args__ = (CheckConstraint(OUTCOMES, name="outcome"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    feedback_id: Mapped[str] = mapped_column(Text, ForeignKey("feedback.id"), index=True)
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"))
    item_id: Mapped[str | None] = mapped_column(Text)
    """Null for missed items."""
    collection: Mapped[str] = mapped_column(Text)
    outcome: Mapped[str] = mapped_column(Text)
    changed_fields: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    final_value: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    credited: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
    """Memory ids credited or blamed for this item, so a later revision can undo it."""
