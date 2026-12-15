"""Helpers for `remember` tests: an agent to own the scope, and a writer per run."""

from sqlalchemy.orm import Session

from platform_core.definitions.agents import RememberTool
from platform_db.models import Agent
from platform_db.repositories.memory import Scope, Writer

LESSON = "Read the page map before reading pages one by one."


def scope(db: Session) -> Scope:
    db.add(Agent(id="agt_1", name="sample.coder", owner="local"))
    db.flush()
    return Scope("agt_1", "sample.coder")


def writer(where: Scope, case: str, given: set[str] | None = None, **policy) -> Writer:
    return Writer(
        scope=where,
        keys={"source": "ehr"},
        run_id=f"run_{case}",
        case_key=f"case_{case}",
        agent_version="draft",
        skill_versions=[],
        given=given or set(),
        policy=RememberTool(enabled=True, **policy),
    )
