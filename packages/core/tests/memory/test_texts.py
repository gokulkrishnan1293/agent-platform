from platform_core.definitions.agents import MemoryPolicy, item_collections
from platform_core.memory import (
    correction_signature,
    correction_text,
    find_identifiers,
    input_case_key,
    lesson_text,
    search_terms,
    take_citations,
    task_keys,
    with_citations,
)

SCHEMA = {
    "type": "object",
    "properties": {"findings": {"type": "array", "items": {"type": "object", "additionalProperties": False}}},
    "x-item-collections": {"findings": {"path": "findings", "label": "code"}},
}


def test_identifier_check():
    assert find_identifiers("Code I10 moved to page 4") == []
    assert set(find_identifiers("mail a.b@example.org, DOB: 01/02/1960, 123-45-6789")) == {
        "email",
        "date_of_birth",
        "national_id",
    }
    assert find_identifiers("account 1234567890") == ["long_number"]


def test_case_key_ignores_key_order():
    assert input_case_key({"a": 1, "b": [2]}) == input_case_key({"b": [2], "a": 1})
    assert input_case_key({"a": 1}).startswith("sha256:")


def test_signature_folds_match_values():
    one = correction_signature("findings", "corrected", ["b", "a"], {"code": "I10 "})
    assert one == correction_signature("findings", "corrected", ["a", "b"], {"code": "i10"})


def test_texts():
    text = correction_text("findings", "corrected", {"code": "I10"}, {"page": 3}, {"page": 5})
    assert text == "For findings with code=I10 in a similar case: page: you returned 3, reviewed 5."
    lesson = lesson_text("findings", "corrected", {"code": "I10"}, {"page": (3, 5)}, 3)
    assert lesson == "For findings with code=I10: reviewers changed page from 3 to 5 in 3 cases."
    assert "removed by reviewers in 4 cases" in lesson_text("findings", "extra", {"code": "X"}, {}, 4)


def test_keys_and_terms_from_input():
    policy = MemoryPolicy(keys={"kind": "$input.kind", "late": "$steps.a.b"}, search_from=["$input.codes"])
    value = {"kind": "er", "codes": ["I10", {"c": "E11"}, "I10"]}
    assert task_keys(policy, value) == {"kind": "er"}
    assert search_terms(policy, value) == ["I10", "E11"]
    assert task_keys(None, value) == {} and search_terms(None, value) == []


def test_citations_round_trip():
    collections = item_collections(SCHEMA)
    offered = with_citations(SCHEMA, collections)
    assert "memory_used" in offered["properties"]["findings"]["items"]["properties"]
    assert "properties" not in SCHEMA["properties"]["findings"]["items"]
    output, cited = take_citations({"findings": [{"code": "A", "memory_used": ["mem_1"]}, {}]}, collections)
    assert output == {"findings": [{"code": "A"}, {}]} and cited == {"findings": [["mem_1"], []]}
