"""What the feedback job needs, read in one short transaction before diffing."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from platform_core.definitions.agents import AgentDefinition
from platform_core.definitions.feedback import FeedbackPolicy
from platform_db.models import Agent, AgentVersion, ApplicationAgent, Feedback, Run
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
    policy: FeedbackPolicy | None = None
    """The application's feedback policy for this agent; None in the playground or without one."""
    mapped: bool = False
    """True when `final` already went through the policy's mapper."""


def _policy(db: Session, run: Run) -> FeedbackPolicy | None:
    if run.application_id is None:
        return None
    link = db.get(ApplicationAgent, (run.application_id, run.agent_id))
    raw = link.feedback_policy if link else None
    return FeedbackPolicy.model_validate(raw) if raw else None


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
        _policy(db, run),
        feedback.mapped_answer is not None,
    )
