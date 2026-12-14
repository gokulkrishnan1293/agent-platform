from sqlalchemy import ForeignKey, Integer, Text, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from platform_db.models.base import Base
from platform_db.models.columns import TextId


class RunItem(Base):
    """One element of an item collection in a run's output; written by `validate_output`."""

    __tablename__ = "run_items"

    item_id: Mapped[TextId]
    run_id: Mapped[str] = mapped_column(Text, ForeignKey("runs.id"), index=True)
    collection: Mapped[str] = mapped_column(Text)
    index: Mapped[int] = mapped_column(Integer)
    producer_step: Mapped[str] = mapped_column(Text)
    item_index: Mapped[int | None] = mapped_column(Integer)
    """for_each index of the producing step, if any."""
    memory_used: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"))
