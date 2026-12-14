"""read_page_map@1: page types and roles per page, and the pages where a term appears."""

from pydantic import BaseModel

from platform_core.registry import ToolContext, tool
from platform_tools.documents.document_store import DocumentStore
from platform_tools.documents.page_models import PageMapEntry


class ReadPageMapIn(BaseModel):
    document_id: str
    term: str | None = None


class ReadPageMapOut(BaseModel):
    document_id: str
    page_count: int
    pages: list[PageMapEntry]
    term_pages: list[int] | None = None


@tool(
    name="read_page_map",
    version="1.0.0",
    description=(
        "Return the page map of a document: each page's type and author role (empty until a page map is "
        "built), and, if a term is given, the pages where it appears (case-insensitive). Use this before "
        "reading pages, to decide which to open."
    ),
    tags=["documents"],
)
def read_page_map(inp: ReadPageMapIn, ctx: ToolContext) -> ReadPageMapOut:
    documents = DocumentStore(ctx.store)
    meta = documents.meta(inp.document_id)
    numbers = range(1, meta.page_count + 1)
    pages = documents.page_map(inp.document_id) or [PageMapEntry(page=n) for n in numbers]
    term_pages = None
    if inp.term:
        needle = inp.term.casefold()
        term_pages = [n for n in numbers if needle in documents.page_text(inp.document_id, n).casefold()]
    return ReadPageMapOut(
        document_id=inp.document_id, page_count=meta.page_count, pages=pages, term_pages=term_pages
    )
