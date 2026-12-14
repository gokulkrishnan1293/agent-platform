import asyncio

import pytest

from platform_core.definitions.common import ComparatorOptions
from platform_core.evaluation import Verdict, compare


async def judge(name, options, expected, actual):
    return Verdict(0.4 if name == "judge" else 7.0, f"{name}:{options.rubric}")


@pytest.mark.parametrize(
    ("spec", "expected", "actual", "score"),
    [
        ("exact", "I21.4", "I21.4", 1.0),
        ("exact", "I21.4", "i21.4", 0.0),
        ("normalised", "Chest pain, unspecified.", "chest  PAIN unspecified", 1.0),
        ("set", ["a", "b", "b"], ["b", "a", "b"], 1.0),
        ("set", ["a", "b"], ["a", "c"], 1 / 3),
        ("number", 1.0, 1.0, 1.0),
        (ComparatorOptions(comparator="number", abs_tolerance=0.01), 1.0, 1.005, 1.0),
        (ComparatorOptions(comparator="number", rel_tolerance=0.1), 100, 111, 0.0),
        ("number", 1, "1", 0.0),
        (ComparatorOptions(comparator="judge", rubric="same?"), "a", "b", 0.4),
        ("tool:quote_match@1", "a", "b", 1.0),
    ],
)
def test_comparators(spec, expected, actual, score):
    verdict = asyncio.run(compare(spec, expected, actual, judge))
    assert verdict.score == pytest.approx(score)
    if spec in ("exact", "normalised", "set", "number"):
        assert (verdict.reason == "") == (score == 1.0)


def test_unknown_comparator():
    with pytest.raises(ValueError, match="Unknown comparator"):
        asyncio.run(compare(ComparatorOptions(comparator="fuzzy"), 1, 1, judge))
