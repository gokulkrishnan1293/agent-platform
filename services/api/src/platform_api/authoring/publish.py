"""Previewing and publishing an agent draft. The eval gate is not checked until slice 5."""

from dataclasses import asdict
from typing import Any

from sqlalchemy.orm import Session

from platform_api.authoring.drafts import listed_models, validate
from platform_core.authoring.publishing import PublishPlan, PublishRefused, prepare_publish, summarize_changes
from platform_core.models import ModelCatalog
from platform_db.models import Agent, AgentDraft, AgentVersion
from platform_db.repositories.agents import DbDraftCatalog, latest_version, publish_version


def changes(db: Session, models: ModelCatalog, agent: Agent, draft: AgentDraft) -> dict[str, Any]:
    """What publishing would do: the changes against the latest version, and what would block it."""
    latest = latest_version(db, agent)
    base, base_version = (latest.definition, latest.version) if latest else (None, None)
    summary = summarize_changes(base, base_version, draft.definition)
    blocking = []
    try:
        _plan(db, models, agent, draft, summary.proposed_version)
    except PublishRefused as refused:
        blocking = [asdict(p) for p in refused.problems]
    model_check = "checked against the proxy" if models.proxy_mode() else "skipped: LLM_MODE=fake"
    return asdict(summary) | {"blocking": blocking, "model_check": model_check}


def publish(
    db: Session,
    models: ModelCatalog,
    agent: Agent,
    draft: AgentDraft,
    version: str,
    note: str | None,
    user: str,
) -> AgentVersion:
    """Raises PublishRefused with every reason the draft can't be published as `version`."""
    plan = _plan(db, models, agent, draft, version)
    return publish_version(db, agent, plan, note, user)


def _plan(db: Session, models: ModelCatalog, agent: Agent, draft: AgentDraft, version: str) -> PublishPlan:
    catalog = DbDraftCatalog(db, listed_models(models))
    report = validate(db, models, draft.definition)
    latest = latest_version(db, agent)
    return prepare_publish(
        draft.definition, report, catalog, version, latest.version if latest else None, models.proxy_mode()
    )
