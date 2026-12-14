import hashlib
from pathlib import Path

import pytest

from platform_core.definitions.common import BlobRef
from platform_core.registry import Deadline, ToolContext, ToolError
from platform_core.storage import LocalObjectStore, blob_key

BLOB = "blb_01JF3M1Z9Y8X7W6V5T4S3R2Q1P"


def test_read_blob_checks_sha256(tmp_path: Path) -> None:
    store = LocalObjectStore(tmp_path)
    store.put(blob_key(BLOB), b"hello")
    ctx = ToolContext(run_id=None, store=store, deadline=Deadline.after(1))
    good = BlobRef(blob_id=BLOB, sha256=hashlib.sha256(b"hello").hexdigest())
    assert ctx.read_blob(good) == b"hello"
    with pytest.raises(ToolError) as caught:
        ctx.read_blob(BlobRef(blob_id=BLOB, sha256="0" * 64))
    assert caught.value.code == "checksum_mismatch"
    with pytest.raises(ToolError) as missing:
        ctx.read_blob(BlobRef(blob_id="blb_01JF3M1Z9Y8X7W6V5T4S3R2Q1Q", sha256="0" * 64))
    assert missing.value.code == "not_found"


def test_deadline_remaining_never_negative() -> None:
    assert Deadline.after(-5).remaining() == 0.0
