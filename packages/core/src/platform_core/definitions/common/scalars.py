"""Constrained scalars from common.schema.json#/$defs."""

import re
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, AwareDatetime, Field, StringConstraints

SLUG_PATTERN = r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$"
TOOL_NAME_PATTERN = r"^[a-z][a-z0-9_]*$"
ID_PATTERN = r"^[a-z]{2,4}_[0-9A-HJKMNP-TV-Z]{26}$"
SEMVER_PATTERN = r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"
MAJOR_OR_SEMVER_PATTERN = r"^(0|[1-9]\d*)(\.(0|[1-9]\d*)\.(0|[1-9]\d*))?$"
SHA256_PATTERN = r"^[a-f0-9]{64}$"
REFERENCE_PATTERN = r"^\$(input|steps\.[a-z][a-z0-9_]*|item|index)(\.[A-Za-z_][A-Za-z0-9_]*)*$"
STEP_ID_PATTERN = r"^[a-z][a-z0-9_]*$"

Slug = Annotated[str, StringConstraints(pattern=SLUG_PATTERN, max_length=80)]
ToolName = Annotated[str, StringConstraints(pattern=TOOL_NAME_PATTERN, max_length=80)]
Id = Annotated[str, StringConstraints(pattern=ID_PATTERN)]
Semver = Annotated[str, StringConstraints(pattern=SEMVER_PATTERN)]
MajorOrSemver = Annotated[str, StringConstraints(pattern=MAJOR_OR_SEMVER_PATTERN)]
Sha256 = Annotated[str, StringConstraints(pattern=SHA256_PATTERN)]
Reference = Annotated[str, StringConstraints(pattern=REFERENCE_PATTERN)]
StepId = Annotated[str, StringConstraints(pattern=STEP_ID_PATTERN)]
Timestamp = Annotated[AwareDatetime, Field(strict=False)]
"""RFC 3339 with an offset; parsed from its ISO string even though contracts are strict."""
JsonSchema = dict[str, Any]
"""An embedded JSON Schema; its own validity is checked where it is used, not here."""

VersionOrDraft = Semver | Literal["draft"]
"""An agent version as runs and memory record it."""

_REFERENCE = re.compile(REFERENCE_PATTERN)


def _check_value_or_reference(value: Any) -> Any:
    if isinstance(value, str) and value.startswith("$") and not _REFERENCE.match(value):
        raise ValueError(
            f"{value!r} starts with $ but is not a reference ($input, $steps.<id>, $item, $index)"
        )
    return value


ValueOrReference = Annotated[Any, AfterValidator(_check_value_or_reference)]
"""A literal, or a string starting with $ that must be a valid reference."""
