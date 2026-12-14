"""References to registered tools and skill versions."""

from typing import Annotated, Literal

from pydantic import Field

from platform_core.definitions.common.base import Contract
from platform_core.definitions.common.scalars import MajorOrSemver, Slug, ToolName

SkillVersionNumber = Annotated[int, Field(ge=1)]


class ToolRef(Contract):
    name: ToolName
    version: MajorOrSemver
    """Major in drafts; exact semver in published versions."""


class SkillRef(Contract):
    name: Slug
    version: SkillVersionNumber | Literal["draft"]
