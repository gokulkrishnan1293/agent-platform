"""Memory items in their contract shape (memory-item.schema.json), plus review fields for the UI."""

from typing import Any

from fastapi.encoders import jsonable_encoder

from platform_db.models import Memory

OPTIONAL = ("body", "signature", "case_key", "case_count", "confidence", "addressed_by_version", "expires_at")


def to_contract(item: Memory, agent: str) -> dict[str, Any]:
    scope: dict[str, Any] = {"kind": item.scope_kind, "agent": agent}
    if item.application_id:
        scope["application_id"] = item.application_id
    data: dict[str, Any] = dict(
        id=item.id,
        scope=scope,
        kind=item.kind,
        status=item.status,
        text=item.text,
        keys=item.keys,
        helped=item.helped,
        hurt=item.hurt,
        uses=item.uses,
        provenance=item.provenance,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )
    data.update({k: getattr(item, k) for k in OPTIONAL if getattr(item, k) is not None})
    return jsonable_encoder(data)


def to_view(item: Memory, agent: str) -> dict[str, Any]:
    """The contract shape and `flag`, which only the UI needs."""
    return to_contract(item, agent) | ({"flag": item.flag} if item.flag else {})
