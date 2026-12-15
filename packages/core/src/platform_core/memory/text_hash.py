"""The key `remember` matches exact repeats by: the sha256 of the folded text (docs/06-memory.md)."""

import hashlib

from platform_core.evaluation.normalise import fold


def text_hash(text: str) -> str:
    """Case, punctuation and whitespace don't count; the same lesson reworded does."""
    return hashlib.sha256(fold(text).encode()).hexdigest()
