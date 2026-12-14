"""The text layer of each page of a PDF."""

import io

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from platform_core.registry import ToolError


def pdf_page_texts(data: bytes) -> list[str]:
    if not data.startswith(b"%PDF-"):
        raise ToolError("unsupported_document", "the document is not a PDF")
    try:
        reader = PdfReader(io.BytesIO(data))
        return [(page.extract_text() or "").strip() for page in reader.pages]
    except PdfReadError as error:
        raise ToolError("unsupported_document", f"the PDF can't be read: {error}") from None
