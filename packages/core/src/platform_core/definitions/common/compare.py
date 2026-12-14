"""How outputs are compared to expected or final answers (evals and feedback)."""

from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from platform_core.definitions.common.base import Contract, OpenContract
from platform_core.definitions.common.scalars import Slug

ComparatorName = Literal["exact", "normalised", "set", "number", "judge"]
ToolComparator = Annotated[str, StringConstraints(pattern=r"^tool:[a-z][a-z0-9_]*@\d+$")]


class ComparatorOptions(OpenContract):
    comparator: str
    abs_tolerance: float | None = None
    rel_tolerance: float | None = None
    rubric: str | None = None


Comparator = ComparatorName | ToolComparator | ComparatorOptions


class CollectionCompare(Contract):
    match: Annotated[list[str], Field(min_length=1)]
    """Fields that pair an item with its counterpart."""
    compare: dict[str, Comparator] | None = None
    """Fields whose difference counts, with how to compare them."""
    producer_step: Slug | None = None
    """Step charged with missed items (feedback only)."""
