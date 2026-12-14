"""Fixtures for tool tests: a tool context on a temporary object store holding the synthetic sample."""

import asyncio
import hashlib
from pathlib import Path
from typing import Any

import pytest

import platform_tools
from platform_core.definitions.common import BlobRef
from platform_core.registry import Deadline, ToolContext, call_tool
from platform_core.storage import LocalObjectStore, blob_key

SAMPLE = Path(__file__).resolve().parents[3] / "data" / "samples" / "er-record-sample.pdf"
SAMPLE_BLOB = "blb_01JF3M1Z9Y8X7W6V5T4S3R2Q1P"


@pytest.fixture
def ctx(tmp_path: Path) -> ToolContext:
    return ToolContext(run_id=None, store=LocalObjectStore(tmp_path), deadline=Deadline.after(10))


def put_blob(ctx: ToolContext, data: bytes, blob_id: str = SAMPLE_BLOB) -> dict[str, Any]:
    ctx.store.put(blob_key(blob_id), data)
    return BlobRef(blob_id=blob_id, sha256=hashlib.sha256(data).hexdigest()).model_dump(exclude_none=True)


def call(name: str, args: dict[str, Any], ctx: ToolContext) -> dict[str, Any]:
    registered = platform_tools.load().get(name, "1.0.0")
    assert registered is not None, name
    return asyncio.run(call_tool(registered, args, ctx)).output


@pytest.fixture
def sample_document(ctx: ToolContext) -> str:
    """The sample split into a document; its id."""
    return str(call("split_document", {"document": put_blob(ctx, SAMPLE.read_bytes())}, ctx)["document_id"])
