"""A pointer to a stored blob (file or large payload)."""

from typing import Annotated

from pydantic import Field

from platform_core.definitions.common.base import Contract
from platform_core.definitions.common.scalars import Id, Sha256


class BlobRef(Contract):
    blob_id: Id
    sha256: Sha256
    mime: str | None = None
    size: Annotated[int, Field(ge=0)] | None = None
