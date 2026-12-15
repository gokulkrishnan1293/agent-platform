"""`remember`: save an agent's lesson or fact, or count its case for the same one (docs/06-memory.md)."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_core.definitions.agents import RememberTool
from platform_core.memory import find_identifiers, text_hash
from platform_db.repositories.memory.items import new_item
from platform_db.repositories.memory.remember_match import Match, find_match
from platform_db.repositories.memory.scope import Scope

MAX_PROPOSED = 5


@dataclass(frozen=True)
class Writer:
    """The run that is writing, as the platform knows it; the model sets none of this."""

    scope: Scope
    keys: dict[str, Any]
    run_id: str
    case_key: str
    agent_version: str
    skill_versions: list[dict[str, Any]]
    given: set[str]
    """Ids the run was given (preloaded or recalled): a lesson the agent read can't confirm itself."""
    policy: RememberTool


def remember(db: Session, w: Writer, text: str, kind: str, same_as: str | None, step: str) -> dict[str, Any]:
    db.execute(select(func.pg_advisory_xact_lock(func.hashtext(w.scope.label))))
    if find_identifiers(text):
        return dict(result="rejected", reason="identifier_found")
    match = find_match(db, w.scope, w.keys, text, same_as, w.policy.similarity)
    if match is None:
        return _save(db, w, text, kind, step)
    found = dict(memory_id=match.item.id, kind=match.item.kind, text=match.item.text, matched_by=match.by)
    found |= {"similarity": match.similarity} if match.similarity is not None else {}
    if match.item.status == "retired":
        return found | dict(result="already_known", reason="retired")
    if match.item.id in w.given:
        return found | dict(result="already_known", reason="given_to_this_run")
    if w.case_key in (match.item.provenance.get("case_keys") or []):
        return found | dict(result="already_known", reason="same_case")
    _support(match, w, text)
    return found | dict(result="supported")


def _activates(policy: RememberTool, cases: int) -> bool:
    return policy.activate_after > 0 and cases >= policy.activate_after


def _save(db: Session, w: Writer, text: str, kind: str, step: str) -> dict[str, Any]:
    provenance = dict(
        agent_version=w.agent_version,
        skill_versions=w.skill_versions,
        run_ids=[w.run_id],
        case_keys=[w.case_key],
        written_by="agent",
    )
    status = "active" if _activates(w.policy, 1) else "candidate"
    item = new_item(
        w.scope, kind, status, text, w.agent_version, provenance, keys=w.keys, case_count=1,
        skill_versions=w.skill_versions, body=dict(producer_step=step),
    )  # fmt: skip
    db.add(item)
    return dict(result="saved", memory_id=item.id, kind=kind)


def _support(match: Match, w: Writer, text: str) -> None:
    item = match.item
    provenance = dict(item.provenance)
    provenance["run_ids"] = [*(provenance.get("run_ids") or []), w.run_id]
    provenance["case_keys"] = [*(provenance.get("case_keys") or []), w.case_key]
    item.provenance = provenance
    item.case_count = (item.case_count or 0) + 1
    if text_hash(text) != item.text_hash:
        body = dict(item.body or {})
        proposed = [dict(text=text, run_id=w.run_id), *(body.get("proposed_texts") or [])]
        item.body = body | dict(proposed_texts=proposed[:MAX_PROPOSED])
    agent_written = provenance.get("written_by") == "agent"
    if (
        item.status == "candidate"
        and agent_written
        and not item.flag
        and _activates(w.policy, item.case_count)
    ):
        item.status = "active"
    item.updated_at = datetime.now(UTC)
