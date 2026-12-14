import pytest

from platform_core.authoring.publishing import (
    PublishRefused,
    breaking_changes,
    prepare_publish,
    propose_version,
    summarize_changes,
)
from platform_core.authoring.validation import validate_draft

from .catalog_fake import FakeCatalog, reader


def _publish(definition: dict, version: str = "0.1.0", latest: str | None = None, **catalog: object):
    fake = FakeCatalog(**catalog)  # type: ignore[arg-type]
    return prepare_publish(definition, validate_draft(definition, fake), fake, version, latest, True)


def test_publish_resolves_tools_and_records_links() -> None:
    plan = _publish(reader())
    assert plan.definition["version"] == "0.1.0"
    assert plan.definition["steps"][0]["tool"]["version"] == "1.0.0"
    assert plan.tools == [("read_page", "1.0.0"), ("split_document", "1.0.0")]
    assert plan.skills == [("reader.extract", 1)] and len(plan.definition_hash) == 64


def test_publish_refuses_errors_draft_skills_old_versions_and_unknown_models() -> None:
    draft = reader()
    draft["steps"][1]["skill"]["version"] = "draft"
    with pytest.raises(PublishRefused) as refused:
        _publish(draft, version="0.1.0", latest="0.1.0", listed=None)
    codes = {p.code for p in refused.value.problems}
    assert codes == {"skill_unpublished", "bad_version", "models_unavailable"}
    with pytest.raises(PublishRefused):
        _publish(reader(steps=[]))


def test_breaking_changes_and_proposed_version() -> None:
    old = {
        "type": "object",
        "required": ["a"],
        "properties": {"a": {"type": "string"}, "b": {"type": "integer"}},
    }
    new = {
        "type": "object",
        "required": ["c"],
        "properties": {"a": {"type": "integer"}, "c": {"type": "string"}},
    }
    assert breaking_changes(old, new, "input") == [
        "input field b removed",
        "input field a changed type",
        "input field c is now required",
    ]
    assert breaking_changes(old, new, "output")[-1] == "output field a is no longer always present"
    assert propose_version(None, False) == "0.1.0"
    assert propose_version("0.3.2", False) == "0.4.0" and propose_version("0.3.2", True) == "1.0.0"


def test_summary_lists_what_changed() -> None:
    base = reader(version="0.1.0")
    draft = reader(model={"name": "model-b"})
    draft["steps"][1]["skill"]["version"] = 2
    draft["steps"][1]["tools"] = []
    changes = summarize_changes(base, "0.1.0", draft)
    assert changes.proposed_version == "0.2.0" and changes.breaking == []
    assert changes.skills == ["read_pages: reader.extract v1 → reader.extract v2"]
    assert changes.tools_removed == ["read_page@1"] and changes.model == "model-a → model-b"
    assert summarize_changes(None, None, draft).proposed_version == "0.1.0"
