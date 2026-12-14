"""read_page@1: the text of one page."""

from pydantic import BaseModel, Field

from platform_core.registry import ToolContext, tool
from platform_tools.documents.document_store import DocumentStore


class ReadPageIn(BaseModel):
    document_id: str
    page: int = Field(ge=1, description="1-based page number.")


class ReadPageOut(BaseModel):
    document_id: str
    page: int
    text: str
    chars: int


@tool(
    name="read_page",
    version="1.0.0",
    description=(
        "Return the text of one page of a split document. Use read_page_map first to decide which pages to "
        "read; read only the pages you need."
    ),
    tags=["documents"],
)
def read_page(inp: ReadPageIn, ctx: ToolContext) -> ReadPageOut:
    text = DocumentStore(ctx.store).page_text(inp.document_id, inp.page)
    return ReadPageOut(document_id=inp.document_id, page=inp.page, text=text, chars=len(text))
