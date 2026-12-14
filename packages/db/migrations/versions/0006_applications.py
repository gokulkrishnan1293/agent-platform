"""Applications: applications, application_agents; application foreign keys from runs, memories, feedback.

Arrives in slice 7 (docs/09-applications.md, docs/11-data-model.md#applications).

Revision ID: 0006
Revises: 0005
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)
REFERENCING = ("runs", "memories", "feedback")


def _text(name: str, *args: object, **kwargs: object) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, *args, **kwargs)


def upgrade() -> None:
    op.create_table(
        "applications",
        _text("id", primary_key=True),
        _text("name", unique=True, nullable=False),
        _text("description"),
        _text("status", server_default="active", nullable=False),
        sa.Column("created_at", TZ, server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("status IN ('active', 'paused')", name="status"),
    )
    op.create_table(
        "application_agents",
        _text("application_id", sa.ForeignKey("applications.id"), primary_key=True),
        _text("agent_id", sa.ForeignKey("agents.id"), primary_key=True),
        _text("pinned_version_id", sa.ForeignKey("agent_versions.id"), nullable=False),
        _text("memory_mode", server_default="on", nullable=False),
        sa.Column("feedback_policy", JSONB),
        sa.Column("linked_at", TZ, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", TZ, server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("memory_mode IN ('on', 'off')", name="memory_mode"),
    )
    for table in REFERENCING:
        name = f"fk_{table}_application_id_applications"
        op.create_foreign_key(name, table, "applications", ["application_id"], ["id"])
    op.create_index("ix_feedback_application_id_received_at", "feedback", ["application_id", "received_at"])


def downgrade() -> None:
    op.drop_index("ix_feedback_application_id_received_at", "feedback")
    for table in REFERENCING:
        op.drop_constraint(f"fk_{table}_application_id_applications", table, type_="foreignkey")
    op.drop_table("application_agents")
    op.drop_table("applications")
