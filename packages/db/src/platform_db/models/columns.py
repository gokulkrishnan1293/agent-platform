"""Column types shared by every model: text ids, user references and timestamps."""

from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.orm import mapped_column

TextId = Annotated[str, mapped_column(Text, primary_key=True)]
"""A `<prefix>_<ulid>` primary key (docs/11-data-model.md#ids)."""

UserRef = Annotated[str, mapped_column(Text, ForeignKey("users.id"))]
"""Who did something; phase 1 has only the seeded user `local`."""

CreatedAt = Annotated[datetime, mapped_column(DateTime(timezone=True), server_default=func.now())]

Timestamp = Annotated[datetime, mapped_column(DateTime(timezone=True))]
