"""Where a memory item came from: versions, runs, cases, feedback and who wrote it."""

from typing import Literal

from platform_core.definitions.common import Id, OpenContract, SkillRef, VersionOrDraft


class Provenance(OpenContract):
    agent_version: VersionOrDraft
    skill_versions: list[SkillRef] | None = None
    run_ids: list[Id] | None = None
    case_keys: list[str] | None = None
    feedback_ids: list[Id] | None = None
    source_memory_ids: list[Id] | None = None
    """For promoted lessons and facts."""
    written_by: Literal["write_episode", "feedback_job", "promotion_job", "person", "agent"] | None = None
    author: str | None = None
