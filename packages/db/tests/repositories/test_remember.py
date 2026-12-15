"""`remember`: repeats count as support from distinct cases; never self-support, never a retired item."""

import threading
from dataclasses import replace

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from platform_db.models import Memory
from platform_db.repositories.memory import remember

from .remember_support import LESSON, scope, writer

pytestmark = pytest.mark.db


def test_repeats_add_support_from_distinct_cases_and_activate_at_the_threshold(db: Session):
    where = scope(db)
    saved = remember(db, writer(where, "a"), LESSON, "lesson", None, "classify")
    assert saved["result"] == "saved"
    shouted = remember(db, writer(where, "a"), LESSON.upper(), "lesson", None, "classify")
    assert (shouted["result"], shouted["reason"], shouted["matched_by"]) == (
        "already_known",
        "same_case",
        "hash",
    )
    reworded = "Read the page map before you read the pages one by one."
    near = remember(db, writer(where, "b"), reworded, "lesson", None, "classify")
    assert (near["result"], near["matched_by"]) == ("supported", "similar") and near["similarity"] >= 0.6
    item = db.get_one(Memory, saved["memory_id"])
    assert item.status == "candidate" and item.case_count == 2
    assert item.body["proposed_texts"] == [{"text": reworded, "run_id": "run_b"}]
    named = remember(db, writer(where, "c"), "Use the map first.", "lesson", item.id, "classify")
    assert (named["result"], named["matched_by"]) == ("supported", "same_as")
    assert (item.status, item.case_count) == ("active", 3)


def test_unrelated_text_and_other_task_keys_make_a_new_item(db: Session):
    where = scope(db)
    first = remember(db, writer(where, "a"), LESSON, "lesson", None, "classify")
    other = remember(db, writer(where, "b"), "Codes on discharge pages are final.", "fact", None, "classify")
    assert other["result"] == "saved" and other["memory_id"] != first["memory_id"]
    elsewhere = replace(writer(where, "c"), keys={"source": "fax"})
    assert remember(db, elsewhere, LESSON, "lesson", None, "classify")["result"] == "saved"


def test_given_retired_flagged_and_identifier_cases(db: Session):
    where = scope(db)
    saved = remember(db, writer(where, "a"), LESSON, "lesson", None, "classify")
    item = db.get_one(Memory, saved["memory_id"])
    given = remember(db, writer(where, "b", {item.id}), LESSON, "lesson", None, "classify")
    assert given["reason"] == "given_to_this_run" and item.case_count == 1
    item.flag = "demoted: hurt 3, helped 0"
    for case in ("c", "d"):
        remember(db, writer(where, case), LESSON, "lesson", None, "classify")
    assert (item.case_count, item.status) == (3, "candidate")
    item.status = "retired"
    assert remember(db, writer(where, "e"), LESSON, "lesson", None, "classify")["reason"] == "retired"
    leak = remember(db, writer(where, "f"), "Email jane@example.com first.", "lesson", None, "classify")
    assert leak == {"result": "rejected", "reason": "identifier_found"}


def test_reviewer_only_activation_and_concurrent_saves(db: Session):
    where = scope(db)
    db.commit()
    for case in "abc":
        remember(db, writer(where, case, activate_after=0), LESSON, "lesson", None, "classify")
    assert db.scalar(select(Memory.status)) == "candidate"
    db.rollback()

    def save(case: str) -> None:
        with Session(db.get_bind()) as own, own.begin():
            remember(own, writer(where, case), "Check every page.", "lesson", None, "classify")

    threads = [threading.Thread(target=save, args=(c,)) for c in "xy"]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert db.scalar(select(func.count()).select_from(Memory)) == 1
