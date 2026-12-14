"""Per-page shapes the document tools return."""

from pydantic import BaseModel, Field


class PageSummary(BaseModel):
    page: int = Field(ge=1, description="1-based page number.")
    chars: int = Field(ge=0, description="Characters of text on the page; 0 means no text layer.")


class PageMapEntry(BaseModel):
    page: int = Field(ge=1)
    page_type: str | None = Field(None, description="Set once a page map is built; empty before.")
    author_role: str | None = Field(None, description="Set once a page map is built; empty before.")
