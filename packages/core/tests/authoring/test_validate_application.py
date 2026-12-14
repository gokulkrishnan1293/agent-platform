from typing import Any

from platform_core.authoring.applications import ancestors, last_steps, validate_application, waits_for
from platform_core.definitions.applications import ApplicationDefinition

from .app_catalog_fake import FakeApplicationCatalog, agent_step, appeal

POLICY = {
    "key": "case_key",
    "collections": {"codes": {"match": ["code"]}},
    "mapper": {"name": "x", "version": "1"},
}


def _problems(definition: dict[str, Any]) -> set[tuple[Any, ...]]:
    report = validate_application(definition, FakeApplicationCatalog())
    return {(p.severity, p.code, p.step, p.field) for p in report.problems}


def test_valid_workflow_offers_only_steps_it_runs_after() -> None:
    report = validate_application(appeal(), FakeApplicationCatalog())
    assert report.problems == []
    offered = {o.ref for o in report.references["audit"]}
    assert "$steps.read.document_id" in offered and not any(r.startswith("$steps.code") for r in offered)
    assert "$steps.code.findings" in {o.ref for o in report.outputs}


def test_after_defaults_to_the_previous_step_and_empty_starts_with_the_run() -> None:
    steps = ApplicationDefinition.model_validate(appeal()).steps
    steps[1].after, steps[2].after = None, []
    waits = waits_for(list(steps))
    assert waits == {"read": [], "code": ["read"], "audit": []}
    assert ancestors(waits, "code") == {"read"} and last_steps(waits) == ["code", "audit"]


def test_a_parallel_step_cannot_be_referenced() -> None:
    definition = appeal()
    definition["steps"][2]["inputs"]["document_id"] = "$steps.code.findings"
    assert ("error", "bad_reference", "audit", "inputs.document_id") in _problems(definition)


def test_after_names_earlier_steps_only() -> None:
    definition = appeal()
    definition["steps"][1]["after"] = ["audit", "code", "nowhere"]
    found = _problems(definition)
    for index in range(3):
        assert ("error", "bad_after", "code", f"after.{index}") in found


def test_each_agent_runs_in_one_step_with_fitting_inputs() -> None:
    definition = appeal()
    definition["steps"][2]["agent"] = {"name": "coder", "version": "1.0.0"}
    definition["steps"][0]["inputs"] = {"document": "$input.document", "extra": 1}
    definition["steps"][1]["inputs"] = {}
    found = _problems(definition)
    assert ("error", "agent_reused", "audit", "agent.name") in found
    assert ("error", "unknown_input", "read", "inputs.extra") in found
    assert ("error", "missing_input", "code", "inputs.document_id") in found


def test_pins_must_be_published_and_policies_must_fit() -> None:
    definition = appeal()
    definition["steps"][0]["feedback_policy"] = POLICY
    definition["steps"][1]["agent"]["version"] = "0.9.0"
    definition["steps"][2]["agent"]["version"] = "9.0.0"
    found = _problems(definition)
    assert ("error", "version_deprecated", "code", "agent.version") in found
    assert ("error", "agent_version_not_found", "audit", "agent.version") in found
    assert ("error", "invalid_policy", "read", "feedback_policy.collections.codes") in found
    assert ("error", "invalid_policy", "read", "feedback_policy.mapper") in found


def test_output_is_required_with_several_last_steps_and_must_fit() -> None:
    without = appeal()
    del without["output"]
    assert ("error", "output_required", None, "output") in _problems(without)
    found = _problems(appeal(output={"findings": "$steps.audit.notes", "extra": "$steps.read"}))
    assert ("error", "type_mismatch", None, "output.findings") in found
    assert ("error", "unknown_output", None, "output.extra") in found
    notes_only = appeal(output={"notes": "$steps.audit.notes"})
    assert ("error", "missing_output", None, "output.findings") in _problems(notes_only)


def test_an_empty_draft_asks_for_a_step_and_tool_steps_need_no_agent() -> None:
    assert ("error", "no_steps", None, None) in _problems(appeal(steps=[]))
    split = {
        "id": "split",
        "type": "tool",
        "tool": {"name": "split_document", "version": "1"},
        "inputs": {"document": "$input.document"},
    }
    code = agent_step("code", "coder", "1.0.0", inputs={"document_id": "$steps.split.document_id"})
    assert _problems(appeal(steps=[split, code], output={"findings": "$steps.code.findings"})) == set()
