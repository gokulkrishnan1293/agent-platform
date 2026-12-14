"""The definition_hash: sha256 of the definition's canonical JSON (sorted keys, no spaces)."""

import hashlib
import json
from typing import Any


def definition_hash(definition: dict[str, Any]) -> str:
    canonical = json.dumps(definition, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()
