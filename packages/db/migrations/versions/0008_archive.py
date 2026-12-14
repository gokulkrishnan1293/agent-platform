"""Archive: delete stamps `archived_at`, and names are unique only among rows not archived.

Applications gain `archived_at`; agents already have it. The unique constraints on `agents.name` and
`applications.name` become partial unique indexes, so a deleted name can be reused (docs/11-data-model.md).

Revision ID: 0008
Revises: 0007
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = ("agents", "applications")


def upgrade() -> None:
    op.add_column("applications", sa.Column("archived_at", sa.DateTime(timezone=True)))
    for table in TABLES:
        op.drop_constraint(f"uq_{table}_name", table, type_="unique")
        op.create_index(
            f"uq_{table}_name", table, ["name"], unique=True, postgresql_where=sa.text("archived_at IS NULL")
        )


def downgrade() -> None:
    bind = op.get_bind()
    for table in TABLES:
        reused = sa.text(f"SELECT count(*) - count(DISTINCT name) FROM {table}")
        if bind.execute(reused).scalar():
            raise RuntimeError(f"{table} reuse a deleted name; 0007 needs unique names. Rename them first.")
    for table in TABLES:
        op.drop_index(f"uq_{table}_name", table)
        op.create_unique_constraint(f"uq_{table}_name", table, ["name"])
    op.drop_column("applications", "archived_at")
