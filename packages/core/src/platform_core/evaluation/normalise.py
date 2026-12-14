"""Folding strings for the `normalised` comparator: case, whitespace and punctuation."""

import re
import unicodedata
from typing import Any

_PUNCTUATION = re.compile(r"[^\w\s]", re.UNICODE)
_SPACE = re.compile(r"\s+")


def fold(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    return _SPACE.sub(" ", _PUNCTUATION.sub(" ", text)).strip()


def fold_value(value: Any) -> Any:
    """Fold every string inside a JSON value; keys and other scalars stay as they are."""
    if isinstance(value, str):
        return fold(value)
    if isinstance(value, list):
        return [fold_value(v) for v in value]
    if isinstance(value, dict):
        return {k: fold_value(v) for k, v in value.items()}
    return value
