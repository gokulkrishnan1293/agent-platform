"""Grouping corrections for promotion: collection, outcome, changed fields and folded match values."""

import json
from typing import Any

from platform_core.evaluation.normalise import fold_value


def match_values(item: dict[str, Any] | None, match: list[str] | None) -> dict[str, Any]:
    if not isinstance(item, dict) or not match:
        return {}
    return {name: item.get(name) for name in match}


def correction_signature(
    collection: str, outcome: str, changed_fields: list[str], matched: dict[str, Any]
) -> str:
    values = json.dumps(fold_value(matched), sort_keys=True)
    return "|".join([collection, outcome, ",".join(sorted(changed_fields)), values])
