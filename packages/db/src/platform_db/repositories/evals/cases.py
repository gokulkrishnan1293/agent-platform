"""Eval cases. A case keeps its id across revisions; editing inserts the next revision."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import EvalCase


@dataclass(frozen=True)
class NewCase:
    input: dict[str, Any]
    expected: dict[str, Any]
    tags: list[str]
    source: str
    source_ref: str | None = None


def latest_cases(db: Session, eval_set_id: str) -> list[EvalCase]:
    """The newest revision of every case that is not archived, oldest case first."""
    newest = (
        select(EvalCase.id, func.max(EvalCase.revision).label("revision"))
        .where(EvalCase.eval_set_id == eval_set_id, EvalCase.archived_at.is_(None))
        .group_by(EvalCase.id)
        .subquery()
    )
    query = select(EvalCase).join(
        newest, (EvalCase.id == newest.c.id) & (EvalCase.revision == newest.c.revision)
    )
    return list(db.scalars(query.order_by(EvalCase.id)))


def latest_case(db: Session, case_id: str) -> EvalCase | None:
    query = select(EvalCase).where(EvalCase.id == case_id).order_by(EvalCase.revision.desc()).limit(1)
    return db.scalar(query)


def add_cases(db: Session, eval_set_id: str, cases: list[NewCase], user: str) -> list[EvalCase]:
    rows = [
        EvalCase(
            id=new_id(IdPrefix.EVAL_CASE), revision=1, eval_set_id=eval_set_id, created_by=user, **vars(c)
        )
        for c in cases
    ]
    db.add_all(rows)
    db.flush()
    return rows


def revise_case(db: Session, current: EvalCase, case: NewCase, user: str) -> EvalCase:
    fields = vars(case) | {"source": current.source, "source_ref": current.source_ref}
    row = EvalCase(
        id=current.id,
        revision=current.revision + 1,
        eval_set_id=current.eval_set_id,
        created_by=user,
        **fields,
    )
    db.add(row)
    db.flush()
    return row


def archive_case(db: Session, case_id: str) -> None:
    db.execute(update(EvalCase).where(EvalCase.id == case_id).values(archived_at=datetime.now(UTC)))
