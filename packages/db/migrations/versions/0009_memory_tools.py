"""Memory tools: `remember` finds repeats by a hash of the folded text and by trigram similarity.

Adds the `pg_trgm` extension, `memories.text_hash` (backfilled for lessons and facts), an index on it per
scope and a trigram index on `memories.text` (docs/06-memory.md#memory-tools-during-a-task).

Revision ID: 0009
Revises: 0008
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

from platform_core.memory import text_hash

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.add_column("memories", sa.Column("text_hash", sa.Text()))
    bind = op.get_bind()
    rows = bind.execute(
        sa.text("SELECT id, text FROM memories WHERE kind IN ('lesson', 'fact') AND text <> ''")
    )
    update = sa.text("UPDATE memories SET text_hash = :hash WHERE id = :id")
    for memory_id, text in rows.fetchall():
        bind.execute(update, dict(hash=text_hash(text), id=memory_id))
    op.create_index(
        "ix_memories_agent_id_application_id_text_hash",
        "memories",
        ["agent_id", "application_id", "text_hash"],
    )
    op.create_index(
        "ix_memories_text_trgm",
        "memories",
        ["text"],
        postgresql_using="gin",
        postgresql_ops={"text": "gin_trgm_ops"},
    )


def downgrade() -> None:
    op.drop_index("ix_memories_text_trgm", "memories")
    op.drop_index("ix_memories_agent_id_application_id_text_hash", "memories")
    op.drop_column("memories", "text_hash")
