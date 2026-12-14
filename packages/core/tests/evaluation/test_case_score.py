import asyncio

import pytest

from platform_core.definitions.agents.output_schema import ItemCollection
from platform_core.definitions.evals import EvalScoring
from platform_core.evaluation import Verdict, partial_schema, score_case

COLLECTIONS = {"diagnoses": ItemCollection(path="diagnoses"), "pages": ItemCollection(path="pages")}
SCORING = EvalScoring.model_validate(
    {
        "collections": {
            "diagnoses": {"match": ["code"], "compare": {"label": "normalised", "page": "exact"}}
        },
        "fields": {"total": {"comparator": "number", "abs_tolerance": 0.5}},
    }
)
EXPECTED = {
    "diagnoses": [
        {"code": "E11.65", "label": "Type 2 diabetes", "page": 11},
        {"code": "R07.9", "label": "Chest pain", "page": 11},
    ],
    "total": 2,
    "summary": "ok",
}


async def never(*args):
    raise AssertionError("no external comparator in this scoring")


def score(actual, expected=EXPECTED):
    return asyncio.run(score_case(expected, actual, SCORING, COLLECTIONS, never))


def test_perfect_case_passes():
    result = score(EXPECTED | {"extra_key": 1})
    assert result.passed and result.score == 1.0
    assert result.metrics["f1.diagnoses"] == 1.0 and "f1.pages" not in result.metrics


def test_missed_extra_and_changed_items():
    actual = {
        "diagnoses": [
            {"code": "E11.65", "label": "type 2 DIABETES", "page": 10},
            {"code": "I10", "label": "Hypertension", "page": 3},
        ],
        "total": 2.4,
        "summary": "different",
    }
    result = score(actual)
    assert result.metrics["precision.diagnoses"] == 0.5 and result.metrics["recall.diagnoses"] == 0.5
    assert result.metrics["accuracy.diagnoses"] == 0.5
    assert result.metrics["field.total"] == 1.0 and result.metrics["field.summary"] == 0.0
    assert {d["kind"] for d in result.diff} == {"missed", "extra", "changed"}
    assert result.score == pytest.approx((0.5 + 1.0 + 0.0) / 3) and not result.passed


def test_partial_expected_and_failed_run():
    assert score({"total": 9}, expected={"summary": "ok"}).metrics == {"field.summary": 0.0}
    failed = score(None)
    assert set(failed.metrics.values()) == {0.0} and failed.diff[0]["kind"] == "failed"


def test_whole_item_matching_by_default():
    expected = {"pages": [{"page": 1, "text": "a"}]}
    assert score({"pages": [{"page": 1, "text": "a"}]}, expected).passed
    assert score({"pages": [{"page": 1, "text": "b"}]}, expected).metrics["f1.pages"] == 0.0


def test_judge_reaches_external():
    async def judge(name, options, expected, actual):
        return Verdict(0.75, options.rubric or "")

    scoring = EvalScoring.model_validate({"fields": {"summary": {"comparator": "judge", "rubric": "r"}}})
    result = asyncio.run(score_case({"summary": "a"}, {"summary": "b"}, scoring, {}, judge))
    assert result.metrics["field.summary"] == 0.75 and result.diff[0]["reason"] == "r"


def test_partial_schema_keeps_property_named_required():
    schema = {
        "type": "object",
        "required": ["a"],
        "properties": {"required": {"type": "array", "minItems": 1}},
    }
    assert partial_schema(schema) == {"type": "object", "properties": {"required": {"type": "array"}}}
