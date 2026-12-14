"""The registry as draft validation sees it, read once per validation from `tools` and `skill_versions`."""

from typing import Literal

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.authoring.validation import ToolInfo, resolve_tool_version
from platform_db.models import Skill, SkillVersion, Tool


class DbDraftCatalog:
    """Implements `DraftCatalog`. `models` is the proxy's list, or None when there is none."""

    def __init__(self, db: Session, models: list[str] | None) -> None:
        self._tools: dict[str, dict[str, Tool]] = {}
        for tool in db.scalars(select(Tool)):
            self._tools.setdefault(tool.name, {})[tool.version] = tool
        query = select(Skill.name, SkillVersion.version, SkillVersion.status).join(Skill)
        self._skills: set[tuple[str, int | str]] = set()
        for name, version, status in db.execute(query):
            self._skills.add((name, "draft" if status == "draft" else version))
        self._models = models

    def tool(self, name: str, version: str) -> ToolInfo | None:
        versions = self._tools.get(name, {})
        exact = resolve_tool_version(version, [(v, t.status) for v, t in versions.items()])
        if exact is None:
            return None
        row = versions[exact]
        return ToolInfo(row.name, row.version, row.status, row.input_schema, row.output_schema)

    def skill_version_exists(self, name: str, version: int | Literal["draft"]) -> bool:
        return (name, version) in self._skills

    def models(self) -> list[str] | None:
        return self._models
