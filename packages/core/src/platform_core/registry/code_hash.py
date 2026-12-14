"""The code_hash of a tool: sha256 of its function's source."""

import hashlib
import inspect
from collections.abc import Callable
from typing import Any


def code_hash(fn: Callable[..., Any]) -> str:
    return hashlib.sha256(inspect.getsource(fn).encode()).hexdigest()
