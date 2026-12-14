"""Eval sets: one agent's named sets of cases, with their scoring."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.ids import IdPrefix, new_id
from platform_db.models import Agent, EvalSet


def create_set(
    db: Session, agent: Agent, name: str, description: str | None, scoring: dict[str, Any], user: str
) -> EvalSet:
    row = EvalSet(
        id=new_id(IdPrefix.EVAL_SET),
        agent_id=agent.id,
        name=name,
        description=description,
        scoring=scoring,
        created_by=user,
    )
    db.add(row)
    db.flush()
    db.refresh(row)
    return row


def eval_sets(db: Session, agent: Agent) -> list[EvalSet]:
    return list(db.scalars(select(EvalSet).where(EvalSet.agent_id == agent.id).order_by(EvalSet.name)))


def eval_set_named(db: Session, agent_id: str, name: str) -> EvalSet | None:
    return db.scalar(select(EvalSet).where(EvalSet.agent_id == agent_id, EvalSet.name == name))
