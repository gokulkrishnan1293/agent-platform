"""Corrections written by the feedback job, keeping only match and changed fields (stage 2, step 5)."""

from typing import Any

from platform_core.memory import (
    CollectionSettings,
    Outcome,
    correction_signature,
    correction_text,
    match_values,
)
from platform_db.models import Memory
from platform_db.repositories.memory import new_item


def _subset(item: dict[str, Any] | None, fields: list[str]) -> dict[str, Any] | None:
    return {k: item[k] for k in fields if k in item} if isinstance(item, dict) else None


def correction(
    work: Any,
    outcome: Outcome,
    spec: CollectionSettings,
    base: dict[str, Any],
    item_id: str | None,
    producer: str | None,
) -> Memory:
    """`base` carries what every correction of this feedback shares: keys, case, skills, provenance."""
    matched = match_values(outcome.agent_value or outcome.final_value, spec.match)
    kept = list(matched) + outcome.changed_fields
    agent, final = _subset(outcome.agent_value, kept), _subset(outcome.final_value, kept)
    changed_agent = _subset(outcome.agent_value, outcome.changed_fields) or {}
    changed_final = _subset(outcome.final_value, outcome.changed_fields) or {}
    text = correction_text(outcome.collection, outcome.outcome, matched, changed_agent, changed_final)
    body = dict(
        collection=outcome.collection,
        outcome=outcome.outcome,
        agent_value=agent,
        final_value=final,
        changed_fields=outcome.changed_fields,
        matched=matched,
    )
    if item_id:
        body["item_id"] = item_id
    if producer or spec.producer_step:
        body["producer_step"] = producer or spec.producer_step
    signature = correction_signature(outcome.collection, outcome.outcome, outcome.changed_fields, matched)
    return new_item(
        work.scope,
        "correction",
        "active",
        text,
        work.version,
        base["provenance"],
        body=body,
        keys=base["keys"],
        signature=signature,
        case_key=base["case_key"],
        skill_versions=base["skills"],
    )
