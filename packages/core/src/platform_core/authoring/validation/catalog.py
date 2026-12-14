"""What draft validation needs to know about the registry: tools, skill versions and models."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal, Protocol

from platform_core.definitions.common import JsonSchema


@dataclass(frozen=True)
class ToolInfo:
    name: str
    version: str
    """The exact semver a reference resolved to."""
    status: str
    input_schema: JsonSchema
    output_schema: JsonSchema


class DraftCatalog(Protocol):
    def tool(self, name: str, version: str) -> ToolInfo | None:
        """The tool a reference names: the newest present version of a major (`"1"`), or an exact semver."""

    def skill_version_exists(self, name: str, version: int | Literal["draft"]) -> bool: ...

    def models(self) -> list[str] | None:
        """Model ids the proxy lists, or None when no list is available."""


def _key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def resolve_tool_version(requested: str, versions: Iterable[tuple[str, str]]) -> str | None:
    """Pick the exact version a reference means among `(version, status)` pairs; missing tools never match.

    A major (`"1"`) means the newest present `1.x.y`; a semver means exactly that version.
    """
    present = [version for version, status in versions if status != "missing"]
    if "." in requested:
        return requested if requested in present else None
    matching = [version for version in present if version.split(".")[0] == requested]
    return max(matching, key=_key, default=None)
