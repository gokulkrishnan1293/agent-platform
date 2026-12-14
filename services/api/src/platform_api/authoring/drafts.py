"""Validating and saving agent drafts (docs/03-agents.md#versions-drafts-and-publishing)."""

from dataclasses import asdict
from typing import Any

from sqlalchemy.orm import Session

from platform_core.authoring.publishing import definition_hash
from platform_core.authoring.validation import DraftReport, validate_draft
from platform_core.models import ModelCatalog
from platform_db.models import Agent, AgentDraft
from platform_db.repositories.agents import DbDraftCatalog, save_draft

EMPTY_OBJECT = {"type": "object", "properties": {}}


def empty_definition(name: str, description: str) -> dict[str, Any]:
    """A new agent's draft: no steps yet, open contracts, no model."""
    definition = {
        "name": name,
        "version": "draft",
        "input_schema": EMPTY_OBJECT,
        "output_schema": EMPTY_OBJECT,
    }
    return definition | {"model": {}, "steps": []} | ({"description": description} if description else {})


def listed_models(models: ModelCatalog) -> list[str] | None:
    listed = models.list()
    return listed.models if listed.available else None


def validate(db: Session, models: ModelCatalog, definition: dict[str, Any]) -> DraftReport:
    return validate_draft(definition, DbDraftCatalog(db, listed_models(models)))


def report_json(report: DraftReport) -> dict[str, Any]:
    return {
        "problems": [asdict(p) for p in report.problems],
        "references": {step: [asdict(o) for o in options] for step, options in report.references.items()},
        "outputs": [asdict(o) for o in report.outputs],
    }


def save(
    db: Session, models: ModelCatalog, agent: Agent, definition: dict[str, Any], user: str
) -> tuple[AgentDraft, DraftReport]:
    """Store the draft whatever its problems; the name and `version: draft` always come from the agent."""
    definition = definition | {"name": agent.name, "version": "draft"}
    report = validate(db, models, definition)
    draft = save_draft(db, agent, definition, definition_hash(definition), report_json(report), user)
    return draft, report
