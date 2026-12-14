"""Evals: eval_sets, eval_cases (revisioned), eval_runs, eval_results; the gate_eval_run_id foreign key.

Arrives in slice 5 (docs/07-evaluation.md, docs/11-data-model.md#evaluation).

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)
GATE_FK = "fk_agent_versions_gate_eval_run_id_eval_runs"


def _text(name: str, *args: object, **kwargs: object) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, *args, **kwargs)


def _audit() -> list[sa.Column]:  # type: ignore[type-arg]
    return [
        _text("created_by", sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", TZ, server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "eval_sets",
        _text("id", primary_key=True),
        _text("agent_id", sa.ForeignKey("agents.id"), nullable=False),
        _text("name", nullable=False),
        _text("description"),
        sa.Column("scoring", JSONB, server_default="{}", nullable=False),
        *_audit(),
        sa.UniqueConstraint("agent_id", "name"),
    )
    op.create_table(
        "eval_cases",
        _text("id", primary_key=True),
        sa.Column("revision", sa.Integer, primary_key=True),
        _text("eval_set_id", sa.ForeignKey("eval_sets.id"), nullable=False),
        sa.Column("input", JSONB, nullable=False),
        sa.Column("expected", JSONB, nullable=False),
        sa.Column("tags", ARRAY(sa.Text), server_default=sa.text("'{}'"), nullable=False),
        _text("source", nullable=False),
        _text("source_ref"),
        *_audit(),
        sa.Column("archived_at", TZ),
        sa.CheckConstraint("source IN ('manual', 'upload', 'playground', 'feedback')", name="source"),
        sa.CheckConstraint("revision >= 1", name="revision_positive"),
    )
    op.create_index("ix_eval_cases_eval_set_id", "eval_cases", ["eval_set_id"])
    op.create_table(
        "eval_runs",
        _text("id", primary_key=True),
        _text("eval_set_id", sa.ForeignKey("eval_sets.id"), nullable=False),
        _text("agent_id", sa.ForeignKey("agents.id"), nullable=False),
        _text("agent_version_id", sa.ForeignKey("agent_versions.id")),
        _text("definition_hash", nullable=False),
        _text("memory_mode", server_default="off", nullable=False),
        sa.Column("memory_snapshot", JSONB),
        sa.Column("skills", JSONB, nullable=False),
        sa.Column("concurrency", sa.Integer, server_default="4", nullable=False),
        _text("status", server_default="running", nullable=False),
        sa.Column("summary", JSONB),
        *_audit(),
        sa.Column("ended_at", TZ),
        sa.CheckConstraint("status IN ('running', 'succeeded', 'failed')", name="status"),
        sa.CheckConstraint("memory_mode IN ('off', 'frozen')", name="memory_mode"),
        sa.CheckConstraint("concurrency >= 1", name="concurrency_positive"),
    )
    op.create_index("ix_eval_runs_eval_set_id_created_at", "eval_runs", ["eval_set_id", "created_at"])
    op.create_table(
        "eval_results",
        _text("eval_run_id", sa.ForeignKey("eval_runs.id"), primary_key=True),
        _text("eval_case_id", primary_key=True),
        sa.Column("case_revision", sa.Integer, nullable=False),
        _text("run_id", sa.ForeignKey("runs.id"), unique=True, nullable=False),
        sa.Column("released_at", TZ),
        sa.Column("score", sa.Float),
        sa.Column("metrics", JSONB),
        sa.Column("diff", JSONB),
        sa.Column("passed", sa.Boolean),
        sa.Column("scored_at", TZ),
        sa.ForeignKeyConstraint(["eval_case_id", "case_revision"], ["eval_cases.id", "eval_cases.revision"]),
    )
    op.create_foreign_key(GATE_FK, "agent_versions", "eval_runs", ["gate_eval_run_id"], ["id"])


def downgrade() -> None:
    op.drop_constraint(GATE_FK, "agent_versions", type_="foreignkey")
    for table in ("eval_results", "eval_runs", "eval_cases", "eval_sets"):
        op.drop_table(table)
