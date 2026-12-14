"""split_document@1: split a PDF into pages and store their text."""

from pydantic import BaseModel, Field

from platform_core.definitions.common import BlobRef
from platform_core.ids import IdPrefix, new_id
from platform_core.registry import ToolContext, tool
from platform_tools.documents.document_store import DocumentMeta, DocumentStore
from platform_tools.documents.page_models import PageSummary
from platform_tools.documents.pdf_text import pdf_page_texts


class SplitDocumentIn(BaseModel):
    document: BlobRef = Field(description="The uploaded PDF.")


class SplitDocumentOut(BaseModel):
    document_id: str
    page_count: int
    pages: list[PageSummary]


@tool(
    name="split_document",
    version="1.0.0",
    description=(
        "Split an uploaded PDF into pages and store each page's text. Returns a new document_id and one "
        "entry per page (page number and character count), not the text: read pages with read_page."
    ),
    tags=["documents"],
)
def split_document(inp: SplitDocumentIn, ctx: ToolContext) -> SplitDocumentOut:
    texts = pdf_page_texts(ctx.read_blob(inp.document))
    meta = DocumentMeta(document_id=new_id(IdPrefix.DOCUMENT), source=inp.document, page_count=len(texts))
    DocumentStore(ctx.store).save(meta, texts)
    ctx.log("split document", document_id=meta.document_id, pages=len(texts))
    pages = [PageSummary(page=n, chars=len(text)) for n, text in enumerate(texts, start=1)]
    return SplitDocumentOut(document_id=meta.document_id, page_count=len(texts), pages=pages)
