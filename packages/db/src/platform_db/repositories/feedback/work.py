"""What the feedback job needs, read in one short transaction before diffing."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition
from platform_db.models import Agent, AgentVersion, Feedback, Run
from platform_db.repositories.background import Lease
from platform_db.repositories.memory import Scope


@dataclass(frozen=True)
class FeedbackWork:
    lease: Lease
    feedback_id: str
    run_id: str
    output: dict[str, Any]
    final: dict[str, Any]
    partial: bool
    definition: AgentDefinition
    version: str
    """The agent version that made the run, or `draft`."""
    scope: Scope


def load_work(db: Session, lease: Lease) -> FeedbackWork:
    feedback = db.get_one(Feedback, lease.payload["feedback_id"])
    run = db.get_one(Run, feedback.run_id)
    agent = db.get_one(Agent, run.agent_id)
    version = db.get(AgentVersion, run.agent_version_id) if run.agent_version_id else None
    raw = version.definition if version else run.definition_snapshot
    return FeedbackWork(
        lease,
        feedback.id,
        run.id,
        run.output or {},
        feedback.mapped_answer or feedback.final_answer,
        feedback.partial,
        AgentDefinition.model_validate(raw),
        version.version if version else "draft",
        Scope(agent.id, agent.name, run.application_id),
    )
