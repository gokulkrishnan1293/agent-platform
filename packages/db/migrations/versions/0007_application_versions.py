"""Application versions: drafts, immutable versions, the live version; workflow and child runs.

Each existing application gets version 0.1.0 from its links, with no steps, made live
(docs/09-applications.md#versions-drafts-and-publishing, docs/11-data-model.md#applications).

Revision ID: 0007
Revises: 0006
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

from platform_db.migration_steps.application_versions import backfill_versions
from platform_db.migration_steps.application_versions_sql import AGENT_OR_TOOL, GUARD, RUN_KIND

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TZ = sa.DateTime(timezone=True)


def _text(name: str, *args: object, **kwargs: object) -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(name, sa.Text, *args, **kwargs)


def upgrade() -> None:
    op.create_table(
        "application_drafts",
        _text("application_id", sa.ForeignKey("applications.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("definition", JSONB, nullable=False),
        _text("definition_hash", nullable=False),
        _text("updated_by", sa.ForeignKey("users.id"), nullable=False),
        sa.Column("updated_at", TZ, server_default=sa.func.now(), nullable=False),
        sa.Column("validation", JSONB),
    )
    op.create_table(
        "application_versions",
        _text("id", primary_key=True),
        _text("application_id", sa.ForeignKey("applications.id"), nullable=False),
        _text("version", nullable=False),
        sa.Column("definition", JSONB, nullable=False),
        _text("definition_hash", nullable=False),
        _text("status", server_default="published", nullable=False),
        _text("note"),
        _text("published_by", sa.ForeignKey("users.id"), nullable=False),
        sa.Column("published_at", TZ, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("application_id", "version"),
        sa.CheckConstraint("status IN ('published', 'deprecated')", name="status"),
    )
    op.execute(GUARD)
    op.execute("""
        CREATE TRIGGER application_versions_immutable BEFORE UPDATE OR DELETE ON application_versions
        FOR EACH ROW EXECUTE FUNCTION refuse_application_version_change()
    """)
    op.add_column("applications", _text("live_version_id"))
    op.create_foreign_key(
        op.f("fk_applications_live_version_id_application_versions"),
        "applications",
        "application_versions",
        ["live_version_id"],
        ["id"],
    )
    _extend_runs()
    backfill_versions(op.get_bind())


def _extend_runs() -> None:
    op.add_column("runs", _text("application_version_id", sa.ForeignKey("application_versions.id")))
    op.add_column("runs", _text("parent_run_id", sa.ForeignKey("runs.id")))
    op.add_column("runs", _text("parent_step_id"))
    op.add_column("runs", sa.Column("item_index", sa.Integer))
    op.create_index(op.f("ix_runs_parent_run_id"), "runs", ["parent_run_id"])
    op.drop_constraint(op.f("ck_runs_agent_or_tool"), "runs", type_="check")
    op.create_check_constraint(op.f("ck_runs_run_kind"), "runs", RUN_KIND)
    op.create_check_constraint(
        op.f("ck_runs_parent_step"), "runs", "(parent_run_id IS NULL) = (parent_step_id IS NULL)"
    )


def downgrade() -> None:
    workflow_runs = sa.text("SELECT count(*) FROM runs WHERE agent_id IS NULL AND tool_name IS NULL")
    if op.get_bind().execute(workflow_runs).scalar():
        raise RuntimeError("Workflow runs exist; 0006 cannot hold them. Delete them before downgrading.")
    op.drop_constraint(op.f("ck_runs_parent_step"), "runs", type_="check")
    op.drop_constraint(op.f("ck_runs_run_kind"), "runs", type_="check")
    op.create_check_constraint(op.f("ck_runs_agent_or_tool"), "runs", AGENT_OR_TOOL)
    op.drop_index(op.f("ix_runs_parent_run_id"), "runs")
    for column in ("item_index", "parent_step_id", "parent_run_id", "application_version_id"):
        op.drop_column("runs", column)
    op.drop_constraint(op.f("fk_applications_live_version_id_application_versions"), "applications")
    op.drop_column("applications", "live_version_id")
    op.drop_table("application_versions")
    op.execute("DROP FUNCTION refuse_application_version_change()")
    op.drop_table("application_drafts")
