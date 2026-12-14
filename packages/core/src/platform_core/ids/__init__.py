"""Typed ids: `<prefix>_<ulid>` (docs/11-data-model.md#ids)."""

from platform_core.ids.new_id import IdPrefix, new_id
from platform_core.ids.ulid import new_ulid

__all__ = ["IdPrefix", "new_id", "new_ulid"]
