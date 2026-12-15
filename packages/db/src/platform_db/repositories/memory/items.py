"""Creating memory items: every text passes the identifier check first (docs/06-memory.md)."""

from typing import Any

from platform_core.ids import IdPrefix, new_id
from platform_core.memory import find_identifiers, text_hash
from platform_db.models import Memory
from platform_db.repositories.memory.scope import Scope


class IdentifierFound(Exception):
    def __init__(self, reasons: list[str]) -> None:
        super().__init__("the text looks like it holds an identifier: " + ", ".join(reasons))
        self.reasons = reasons


def new_item(
    scope: Scope,
    kind: str,
    status: str,
    text: str,
    agent_version: str,
    provenance: dict[str, Any],
    *,
    refuse: bool = False,
    **fields: Any,
) -> Memory:
    """With `refuse` (a person's text) a failed check raises; otherwise the text is dropped and flagged."""
    reasons = find_identifiers(text)
    if reasons and refuse:
        raise IdentifierFound(reasons)
    if reasons:
        text, fields["flag"] = "", "identifier_dropped: " + ", ".join(reasons)
    if kind in ("lesson", "fact") and text:
        fields.setdefault("text_hash", text_hash(text))
    return Memory(
        id=new_id(IdPrefix.MEMORY),
        scope_kind=scope.kind,
        agent_id=scope.agent_id,
        application_id=scope.application_id,
        kind=kind,
        status=status,
        text=text[:1000],
        agent_version=agent_version,
        provenance=provenance,
        **fields,
    )
