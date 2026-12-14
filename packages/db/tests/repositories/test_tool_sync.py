import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_db.models import Tool
from platform_db.repositories.tools import sync_tools

from .tool_defs import definition

pytestmark = pytest.mark.db


def _rows(db: Session) -> dict[str, Tool]:
    return {f"{t.name}@{t.version}": t for t in db.scalars(select(Tool))}


def test_adds_updates_and_marks_missing(db: Session) -> None:
    first = sync_tools(db, [definition("read_page", "1.0.0"), definition("split_document", "1.0.0")])
    assert first.added == ["read_page@1.0.0", "split_document@1.0.0"]
    db.commit()
    second = sync_tools(db, [definition("read_page", "1.0.0", tags=["documents"])])
    db.commit()
    assert second.updated == ["read_page@1.0.0"] and second.missing == ["split_document@1.0.0"]
    rows = _rows(db)
    assert rows["read_page@1.0.0"].tags == ["documents"]
    assert rows["split_document@1.0.0"].status == "missing"
    assert sync_tools(db, [definition("read_page", "1.0.0")]).missing == []


def test_flags_code_edited_without_a_bump(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0", code="a")])
    db.commit()
    assert _rows(db)["read_page@1.0.0"].code_changed_at is None
    report = sync_tools(db, [definition("read_page", "1.0.0", code="b")])
    db.commit()
    assert report.code_changed == ["read_page@1.0.0"]
    row = _rows(db)["read_page@1.0.0"]
    assert row.code_hash == "b" * 64 and row.code_changed_at is not None


def test_deprecated_and_revived_tools(db: Session) -> None:
    sync_tools(db, [definition("read_page", "1.0.0", status="deprecated")])
    sync_tools(db, [])
    sync_tools(db, [definition("read_page", "1.0.0")])
    db.commit()
    assert _rows(db)["read_page@1.0.0"].status == "active"
