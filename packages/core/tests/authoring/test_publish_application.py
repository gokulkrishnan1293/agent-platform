import pytest

from platform_core.authoring.applications import (
    prepare_application_publish,
    summarize_application_changes,
    validate_application,
)
from platform_core.authoring.publishing import PublishRefused

from .app_catalog_fake import FakeApplicationCatalog, appeal


def test_changes_name_agents_steps_and_propose_after_the_newest_version() -> None:
    live = appeal(version="0.2.0")
    draft = appeal()
    draft["steps"] = draft["steps"][:2]
    draft["steps"][0]["memory_mode"] = "off"
    draft["steps"][1]["agent"]["version"] = "0.9.0"
    changes = summarize_application_changes(live, "0.2.0", "0.3.0", draft)
    assert changes.proposed_version == "0.4.0" and not changes.same_as_live
    assert changes.agents == ["auditor: removed", "coder: 1.0.0 → 0.9.0", "reader: memory on → off"]
    assert changes.steps_removed == ["audit"] and changes.breaking == []
    assert summarize_application_changes(live, "0.2.0", "0.2.0", appeal()).same_as_live


def test_first_publish_is_0_1_0_and_a_breaking_contract_is_a_major() -> None:
    first = summarize_application_changes(None, None, None, appeal())
    assert first.proposed_version == "0.1.0" and first.agents[0] == "auditor: added at 2.0.0"
    narrower = appeal(output_schema={"type": "object", "properties": {"findings": {"type": "array"}}})
    assert summarize_application_changes(appeal(), "1.2.0", "1.2.0", narrower).proposed_version == "2.0.0"


def test_publish_refuses_errors_and_old_versions_and_stamps_the_version() -> None:
    catalog = FakeApplicationCatalog()
    plan = prepare_application_publish(
        appeal(), validate_application(appeal(), catalog), catalog, "0.1.0", None
    )
    assert plan.definition["version"] == "0.1.0" and len(plan.definition_hash) == 64
    broken = appeal()
    broken["steps"][1]["agent"]["version"] = "9.9.9"
    with pytest.raises(PublishRefused) as refused:
        prepare_application_publish(broken, validate_application(broken, catalog), catalog, "0.1.0", "0.1.0")
    assert {"agent_version_not_found", "bad_version"} <= {p.code for p in refused.value.problems}
