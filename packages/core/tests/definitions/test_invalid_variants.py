"""Invalid variants of the examples: the schema and the model must both reject each one."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

Mutation = Callable[[dict[str, Any]], None]
_DELETE = object()


def change(*path: str | int, to: Any = _DELETE) -> Mutation:
    """A mutation that sets (or, with no `to`, deletes) the value at `path`."""

    def mutate(doc: dict[str, Any]) -> None:
        parent: Any = doc
        for key in path[:-1]:
            parent = parent[key]
        if to is _DELETE:
            del parent[path[-1]]
        else:
            parent[path[-1]] = to

    return mutate


VARIANTS: dict[str, tuple[str, Mutation]] = {
    "input_bad_reference": ("agent-reader", change("steps", 0, "inputs", "document", to="$bogus.doc")),
    "for_each_bad_reference": ("agent-reader", change("steps", 1, "for_each", to="$steps.Split.pages")),
    "tool_step_with_skill": ("agent-reader", change("steps", 0, "skill", to={"name": "a", "version": 1})),
    "step_unknown_field": ("agent-reader", change("steps", 0, "for_eachh", to="$input.document")),
    "agent_step_no_output_schema": ("agent-diagnosis", change("steps", 0, "output_schema")),
    "agent_version_not_semver": ("agent-reader", change("version", to="1.0")),
    "model_name_null": ("agent-reader", change("model", "name", to=None)),
    "skill_version_as_string": ("agent-reader", change("steps", 1, "skill", "version", to="2")),
    "tool_ref_with_dot": ("agent-reader", change("steps", 0, "tool", "name", to="documents.split")),
    "item_collection_no_path": (
        "agent-reader",
        change("output_schema", "x-item-collections", "pages", "path"),
    ),
    "tool_name_with_dot": ("tool-read-page-map", change("name", to="read.page_map")),
    "tool_description_short": ("tool-read-page-map", change("description", to="short")),
    "model_call_no_tokens_in": ("run-event-model-call", change("data", "tokens_in")),
    "event_unknown_kind": ("run-event-model-call", change("kind", to="thinking")),
    "app_scope_no_application_id": ("memory-correction", change("scope", "application_id")),
    "correction_body_no_outcome": ("memory-correction", change("body", "outcome")),
    "episode_bad_review_status": ("memory-episode", change("body", "review_status", to="pending")),
    "run_bad_id": ("run", change("id", to="run_123")),
    "run_negative_usage": ("run", change("usage", "tokens_in", to=-1)),
    "run_unknown_field": ("run", change("colour", to="red")),
    "run_no_agent": ("run", change("agent")),
    "run_agent_with_tool": ("run", change("tool", to={"name": "read_page", "version": "1.0.0"})),
    "tool_test_no_tool": ("run-tool-test", change("tool")),
    "tool_test_with_agent": ("run-tool-test", change("agent", to="diagnosis")),
    "tool_test_major_only": ("run-tool-test", change("tool", "version", to="1")),
    "feedback_revision_as_string": ("feedback-request", change("revision", to="1")),
    "policy_unknown_key": ("feedback-policy", change("key", to="run_id")),
    "policy_empty_match": ("feedback-policy", change("collections", "diagnoses", "match", to=[])),
    "unknown_comparator": (
        "feedback-policy",
        change("collections", "diagnoses", "compare", "code_system", to="x"),
    ),
    "eval_case_bad_source": ("eval-case", change("source", to="import")),
    "skill_body_empty": ("skill-version", change("body", to="")),
}


@pytest.mark.parametrize("variant", sorted(VARIANTS))
def test_schema_and_model_both_reject(
    variant: str,
    example: Callable[[str], tuple[dict[str, Any], str, Any]],
    schema_errors: Callable[[str, Any], list[str]],
) -> None:
    name, mutate = VARIANTS[variant]
    doc, ref, model = example(name)
    mutate(doc)
    assert schema_errors(ref, doc), "schema accepted it"
    with pytest.raises(ValidationError):
        model.model_validate(doc)
