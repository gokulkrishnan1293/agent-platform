"""Memory: memories (with full-text search), episodes, memory_reviews; feedback and feedback_items.

Arrives in slice 6 (docs/06-memory.md, docs/11-data-model.md#memory-and-feedback). The feedback tables are
here because playground feedback needs them; their application foreign keys come with applications in 0006.

Revision ID: 0005
Revises: 0004
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSVECTOR

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)


def _text(name: str, *args: object, **kwargs: object) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, *args, **kwargs)


def _now(name: str) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, TZ, server_default=sa.func.now(), nullable=False)


def _count(name: str) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Integer, server_default="0", nullable=False)


def upgrade() -> None:
    op.create_table(
        "memories",
        _text("id", primary_key=True),
        _text("scope_kind", nullable=False),
        _text("agent_id", sa.ForeignKey("agents.id"), nullable=False),
        _text("application_id"),
        _text("kind", nullable=False),
        _text("status", nullable=False),
        _text("text", nullable=False),
        sa.Column("body", JSONB),
        sa.Column("keys", JSONB, server_default="{}", nullable=False),
        _text("signature"),
        _text("case_key"),
        sa.Column("case_count", sa.Integer),
        sa.Column("confidence", sa.Float),
        _count("helped"),
        _count("hurt"),
        _count("uses"),
        sa.Column("provenance", JSONB, nullable=False),
        _text("agent_version", nullable=False),
        sa.Column("skill_versions", JSONB, server_default="[]", nullable=False),
        _text("addressed_by_version"),
        _text("flag"),
        _now("created_at"),
        _now("updated_at"),
        sa.Column("expires_at", TZ),
        sa.Column("tsv", TSVECTOR, sa.Computed("to_tsvector('simple', text)", persisted=True)),
        sa.CheckConstraint("scope_kind IN ('playground', 'application')", name="scope_kind"),
        sa.CheckConstraint("kind IN ('episode', 'correction', 'lesson', 'fact')", name="kind"),
        sa.CheckConstraint(
            "status IN ('candidate', 'active', 'addressed', 'retired', 'expired')", name="status"
        ),
    )
    op.create_index("ix_memories_tsv", "memories", ["tsv"], postgresql_using="gin")
    op.create_index("ix_memories_keys", "memories", ["keys"], postgresql_using="gin")
    op.create_index(
        "ix_memories_agent_id_application_id_kind_signature",
        "memories",
        ["agent_id", "application_id", "kind", "signature"],
    )
    op.create_table(
        "episodes",
        _text("memory_id", sa.ForeignKey("memories.id", ondelete="CASCADE"), primary_key=True),
        _text("run_id", sa.ForeignKey("runs.id"), unique=True, nullable=False),
        _text("case_key"),
        _text("review_status", server_default="awaiting_feedback", nullable=False),
        sa.Column("review_due_at", TZ),
        sa.Column("outcome_counts", JSONB),
        sa.CheckConstraint(
            "review_status IN ('awaiting_feedback', 'reviewed', 'unreviewed')", name="review_status"
        ),
    )
    op.create_table(
        "memory_reviews",
        sa.Column("id", sa.BigInteger, sa.Identity(), primary_key=True),
        _text("memory_id", sa.ForeignKey("memories.id", ondelete="CASCADE"), nullable=False),
        _text("action", nullable=False),
        _text("by", sa.ForeignKey("users.id"), nullable=False),
        _text("note"),
        _now("at"),
        sa.CheckConstraint("action IN ('create', 'approve', 'retire', 'edit', 'address')", name="action"),
    )
    op.create_index("ix_memory_reviews_memory_id", "memory_reviews", ["memory_id"])
    op.create_table(
        "feedback",
        _text("id", primary_key=True),
        _text("application_id"),
        _text("agent_id", sa.ForeignKey("agents.id"), nullable=False),
        _text("case_key"),
        _text("run_id", sa.ForeignKey("runs.id"), nullable=False),
        sa.Column("revision", sa.Integer, nullable=False),
        sa.Column("final_answer", JSONB, nullable=False),
        sa.Column("mapped_answer", JSONB),
        _text("source"),
        sa.Column("partial", sa.Boolean, server_default="false", nullable=False),
        _text("status", server_default="queued", nullable=False),
        sa.Column("error", JSONB),
        _text("created_by", sa.ForeignKey("users.id"), nullable=False),
        _now("received_at"),
        sa.Column("processed_at", TZ),
        sa.UniqueConstraint("run_id", "revision"),
        sa.CheckConstraint("status IN ('queued', 'processed', 'superseded', 'failed')", name="status"),
        sa.CheckConstraint("revision >= 1", name="revision_positive"),
    )
    op.create_table(
        "feedback_items",
        sa.Column("id", sa.BigInteger, sa.Identity(), primary_key=True),
        _text("feedback_id", sa.ForeignKey("feedback.id"), nullable=False),
        _text("run_id", sa.ForeignKey("runs.id"), nullable=False),
        _text("item_id"),
        _text("collection", nullable=False),
        _text("outcome", nullable=False),
        sa.Column("changed_fields", ARRAY(sa.Text), server_default=sa.text("'{}'"), nullable=False),
        sa.Column("final_value", JSONB),
        sa.Column("credited", ARRAY(sa.Text), server_default=sa.text("'{}'"), nullable=False),
        sa.CheckConstraint("outcome IN ('confirmed', 'corrected', 'extra', 'missed')", name="outcome"),
    )
    op.create_index("ix_feedback_items_feedback_id", "feedback_items", ["feedback_id"])


def downgrade() -> None:
    for table in ("feedback_items", "feedback", "memory_reviews", "episodes", "memories"):
        op.drop_table(table)
