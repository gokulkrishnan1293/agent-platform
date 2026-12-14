import json

import pytest

from platform_core.registry import ToolContext, ToolError

from ..conftest import call, put_blob


def test_split_returns_page_summaries_not_text(ctx: ToolContext, sample_document: str) -> None:
    meta = json.loads(ctx.store.get(f"documents/{sample_document}/meta.json"))
    assert sample_document.startswith("doc_") and meta["page_count"] == 7
    out = call("read_page_map", {"document_id": sample_document}, ctx)
    assert [p["page"] for p in out["pages"]] == list(range(1, 8))


def test_read_page(ctx: ToolContext, sample_document: str) -> None:
    out = call("read_page", {"document_id": sample_document, "page": 5}, ctx)
    assert "Laboratory Results" in out["text"] and out["chars"] == len(out["text"])
    with pytest.raises(ToolError) as caught:
        call("read_page", {"document_id": sample_document, "page": 8}, ctx)
    assert caught.value.code == "not_found"


def test_page_map_finds_term_pages_case_insensitively(ctx: ToolContext, sample_document: str) -> None:
    out = call("read_page_map", {"document_id": sample_document, "term": "TROPONIN"}, ctx)
    assert out["term_pages"] == [3, 4, 5]
    assert out["pages"][0] == {"page": 1, "page_type": None, "author_role": None}
    assert call("read_page_map", {"document_id": sample_document}, ctx)["term_pages"] is None


def test_page_map_uses_a_built_map(ctx: ToolContext, sample_document: str) -> None:
    built = [{"page": n, "page_type": "note", "author_role": "MD"} for n in range(1, 8)]
    ctx.store.put(f"documents/{sample_document}/page_map.json", json.dumps(built).encode())
    assert call("read_page_map", {"document_id": sample_document}, ctx)["pages"] == built


def test_refuses_non_pdf_and_unknown_documents(ctx: ToolContext) -> None:
    with pytest.raises(ToolError) as not_pdf:
        call("split_document", {"document": put_blob(ctx, b"plain text")}, ctx)
    assert not_pdf.value.code == "unsupported_document"
    with pytest.raises(ToolError) as unknown:
        call("read_page_map", {"document_id": "doc_01JF3M1Z9Y8X7W6V5T4S3R2Q1Q"}, ctx)
    assert unknown.value.code == "not_found"
