"""Publish notes: agent_versions.note, kept immutable like the rest of a version.

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_GUARD = """
    CREATE OR REPLACE FUNCTION refuse_agent_version_change() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
        IF TG_OP = 'DELETE' OR (NEW.id, NEW.agent_id, NEW.version, NEW.definition, NEW.definition_hash,
                NEW.published_by, NEW.published_at, NEW.gate_eval_run_id{new})
            IS DISTINCT FROM (OLD.id, OLD.agent_id, OLD.version, OLD.definition, OLD.definition_hash,
                OLD.published_by, OLD.published_at, OLD.gate_eval_run_id{old}) THEN
            RAISE EXCEPTION 'agent version % is immutable; only its status may change', OLD.id
                USING ERRCODE = 'integrity_constraint_violation';
        END IF;
        RETURN NEW;
    END $$
"""


def upgrade() -> None:
    op.add_column("agent_versions", sa.Column("note", sa.Text))
    op.execute(_GUARD.format(new=", NEW.note", old=", OLD.note"))


def downgrade() -> None:
    op.execute(_GUARD.format(new="", old=""))
    op.drop_column("agent_versions", "note")
