"""What feedback said about one output item."""

from typing import Any, Literal

from platform_core.definitions.common import Id, OpenContract


class ItemOutcome(OpenContract):
    nullable = frozenset({"final_value"})

    collection: str
    item_id: Id | None = None
    outcome: Literal["confirmed", "corrected", "extra", "missed"]
    changed_fields: list[str] | None = None
    final_value: dict[str, Any] | None = None
