"""The case key of a playground run: a hash of its canonical input, unless the user typed one."""

import hashlib
import json
from typing import Any


def input_case_key(value: dict[str, Any]) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "sha256:" + hashlib.sha256(canonical.encode()).hexdigest()
