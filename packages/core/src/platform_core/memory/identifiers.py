"""The identifier check every memory text passes before it is saved (docs/06-memory.md#identifier-check)."""

import re
from collections.abc import Iterable

PATTERNS: dict[str, re.Pattern[str]] = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "phone": re.compile(r"(?<!\w)(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\w)"),
    "national_id": re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"),
    "date_of_birth": re.compile(
        r"\b(?:dob|d\.o\.b\.?|born)\b\W{0,3}\d{1,4}[/.-]\d{1,2}[/.-]\d{1,4}", re.IGNORECASE
    ),
    "long_number": re.compile(r"\d{9,}"),
}


def find_identifiers(text: str, extra: Iterable[re.Pattern[str]] = ()) -> list[str]:
    """Names of the patterns found in `text`; empty when the text is safe to save."""
    found = [name for name, pattern in PATTERNS.items() if pattern.search(text)]
    found.extend(f"custom:{p.pattern}" for p in extra if p.search(text))
    return found
