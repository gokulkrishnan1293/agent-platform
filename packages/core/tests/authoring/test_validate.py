from typing import Any

from platform_core.authoring.validation import validate_draft

from .catalog_fake import FakeCatalog, reader


def _problems(definition: dict[str, Any], catalog: FakeCatalog | None = None) -> set[tuple[Any, ...]]:
    report = validate_draft(definition, catalog or FakeCatalog())
    return {(p.severity, p.code, p.step, p.field) for p in report.problems}


def test_valid_draft_has_no_problems_and_offers_typed_references() -> None:
    report = validate_draft(reader(), FakeCatalog())
    assert report.problems == []
    offered = {o.ref: o.type for o in report.references["read_pages"]}
    assert offered["$steps.split.pages"] == "array<object>"
    assert offered["$item.page"] == "integer" and offered["$index"] == "integer"
    assert "$item" not in {o.ref for o in report.references["split"]}


def test_empty_draft_asks_for_a_step() -> None:
    assert ("error", "no_steps", None, None) in _problems(reader(steps=[]))


def test_bad_references_are_placed_on_the_step_and_field() -> None:
    definition = reader()
    definition["steps"][0]["inputs"] = {"document": "$steps.read_pages"}
    definition["steps"][1]["inputs"]["document_id"] = "$steps.split.nope"
    found = _problems(definition)
    assert ("error", "bad_reference", "split", "inputs.document") in found
    assert ("error", "bad_reference", "read_pages", "inputs.document_id") in found


def test_tool_inputs_are_typed_required_and_known() -> None:
    definition = reader()
    definition["steps"].append(
        {"id": "first", "type": "tool", "tool": {"name": "read_page", "version": "1"},
         "inputs": {"page": "$steps.split.document_id", "extra": 1}}
    )  # fmt: skip
    found = _problems(definition)
    assert ("error", "type_mismatch", "first", "inputs.page") in found
    assert ("error", "unknown_input", "first", "inputs.extra") in found
    assert ("error", "missing_input", "first", "inputs.document_id") in found


def test_literals_are_checked_against_the_tool_schema() -> None:
    definition = reader()
    definition["steps"].append(
        {"id": "last", "type": "tool", "tool": {"name": "read_page", "version": "1"},
         "inputs": {"page": 0, "document_id": "$steps.split.document_id"}}
    )  # fmt: skip
    assert ("error", "bad_literal", "last", "inputs.page") in _problems(definition)


def test_registry_lookups_and_models() -> None:
    definition = reader(model={})
    definition["steps"][0]["tool"] = {"name": "split_document", "version": "2"}
    definition["steps"][1]["skill"] = {"name": "reader.extract", "version": 7}
    found = _problems(definition)
    assert ("error", "tool_not_found", "split", "tool") in found
    assert ("error", "skill_not_found", "read_pages", "skill") in found
    assert ("error", "model_missing", "read_pages", "model") in found
    assert ("warning", "model_not_listed", None, "model.name") in _problems(reader(model={"name": "x"}))
    assert _problems(reader(model={"name": "x"}), FakeCatalog(listed=None)) == set()


def test_for_each_needs_a_list_and_item_needs_for_each() -> None:
    definition = reader()
    definition["steps"][1]["for_each"] = "$steps.split.document_id"
    assert ("error", "not_a_list", "read_pages", "for_each") in _problems(definition)
    del definition["steps"][1]["for_each"]
    assert ("error", "bad_reference", "read_pages", "inputs.page") in _problems(definition)


def test_shape_errors_name_the_step_and_duplicates_are_caught() -> None:
    definition = reader()
    definition["steps"][1]["max_concurrency"] = 0
    definition["steps"].append(dict(definition["steps"][0]))
    found = _problems(definition)
    assert ("error", "invalid", "read_pages", "max_concurrency") in found
    assert ("error", "duplicate_id", "split", "id") in found


def test_output_and_item_collections() -> None:
    schema = {"type": "object", "properties": {"pages": {"type": "string"}}}
    schema["x-item-collections"] = {"pages": {"path": "pages"}}
    found = _problems(reader(output="$steps.nope", output_schema=schema))
    assert ("error", "bad_reference", None, "output") in found
    assert ("error", "bad_collection", None, "output_schema") in found
