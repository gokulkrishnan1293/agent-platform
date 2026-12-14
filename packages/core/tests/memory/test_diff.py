import asyncio

from platform_core.definitions.agents import item_collections
from platform_core.definitions.common import CollectionCompare
from platform_core.evaluation import Verdict
from platform_core.memory import diff_output, effective_settings


async def never(*args):
    return Verdict(0.0)


SCHEMA = {"x-item-collections": {"findings": {"path": "findings", "label": "code"}}}


def diff(output, final, override=None, partial=False):
    settings = effective_settings(item_collections(SCHEMA), override)
    return asyncio.run(diff_output(output, final, settings, never, partial))


def test_outcomes_per_item_with_agent_defaults():
    output = {"findings": [{"code": "A", "evidence": "x"}, {"code": "B", "evidence": "y"}, {"code": "C"}]}
    final = {"findings": [{"code": "A", "evidence": "X "}, {"code": "B", "evidence": "z"}, {"code": "D"}]}
    found = {(o.collection, o.outcome, o.index, tuple(o.changed_fields)) for o in diff(output, final)}
    assert found == {
        ("findings", "confirmed", 0, ()),
        ("findings", "corrected", 1, ("evidence",)),
        ("findings", "extra", 2, ()),
        ("findings", "missed", None, ()),
    }


def test_application_override_and_partial():
    override = {"findings": CollectionCompare(match=["evidence"], compare={"code": "exact"})}
    output = {"findings": [{"code": "A", "evidence": "x"}, {"code": "B", "evidence": "y"}]}
    final = {"findings": [{"code": "Z", "evidence": "x"}]}
    outcomes = diff(output, final, override, partial=True)
    assert [(o.outcome, o.changed_fields) for o in outcomes] == [("corrected", ["code"])]
    assert diff(output, {}, partial=True) == []


def test_memory_used_is_never_compared():
    output = {"findings": [{"code": "A", "memory_used": ["mem_1"]}]}
    assert diff(output, {"findings": [{"code": "A"}]})[0].outcome == "confirmed"
