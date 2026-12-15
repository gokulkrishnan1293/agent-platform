"""A memory item: episode, correction, lesson or fact (memory-item.schema.json)."""

from typing import Annotated, Any, Literal

from pydantic import Field, model_validator

from platform_core.definitions.common import Contract, Id, Semver, Timestamp
from platform_core.definitions.memory.bodies import CorrectionBody, EpisodeBody, LessonBody
from platform_core.definitions.memory.provenance import Provenance
from platform_core.definitions.memory.scope import MemoryScope

MemoryKind = Literal["episode", "correction", "lesson", "fact"]
MemoryStatus = Literal["candidate", "active", "addressed", "retired", "expired"]
TYPED_BODIES: dict[str, type[Contract]] = {
    "episode": EpisodeBody,
    "correction": CorrectionBody,
    "lesson": LessonBody,
    "fact": LessonBody,
}
Count = Annotated[int, Field(ge=0)]


class MemoryItem(Contract):
    id: Id
    scope: MemoryScope
    kind: MemoryKind
    status: MemoryStatus
    text: Annotated[str, Field(max_length=1000)]
    """What the model is shown. No patient identifiers or record text."""
    body: dict[str, Any] | None = None
    keys: dict[str, str | bool | int | float] | None = None
    """Task keys used to filter recall."""
    signature: str | None = None
    """Grouping key for promotion (corrections, and the lesson promoted from them)."""
    case_key: Annotated[str, Field(max_length=200)] | None = None
    """The case a correction came from."""
    case_count: Count | None = None
    """Distinct cases behind a promoted lesson."""
    confidence: Annotated[float, Field(ge=0, le=1)] | None = None
    helped: Count | None = None
    hurt: Count | None = None
    uses: Count | None = None
    provenance: Provenance
    addressed_by_version: Semver | None = None
    created_at: Timestamp | None = None
    updated_at: Timestamp | None = None
    expires_at: Timestamp | None = None

    @model_validator(mode="after")
    def _check_body(self) -> "MemoryItem":
        self.typed_body()
        return self

    def typed_body(self) -> Contract | dict[str, Any] | None:
        """`body` parsed into its kind's model, or as stored for kinds without a fixed shape."""
        model = TYPED_BODIES.get(self.kind)
        return model.model_validate(self.body) if model and self.body is not None else self.body
