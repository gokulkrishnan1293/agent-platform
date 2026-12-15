"""Every example validates against its schema and round-trips unchanged through its model."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from platform_core.definitions.agents import AgentDefinition, AgentStep, ToolStep, item_collections
from platform_core.definitions.applications import ApplicationDefinition, WorkflowAgentStep
from platform_core.definitions.memory import CorrectionBody, EpisodeBody, MemoryItem
from platform_core.definitions.runs import ModelCallData, RunEvent

SchemaErrors = Callable[[str, Any], list[str]]
LoadExample = Callable[[str], tuple[dict[str, Any], str, Any]]


def test_schema_is_valid_draft_2020_12(schema_path: Path) -> None:
    Draft202012Validator.check_schema(json.loads(schema_path.read_text(encoding="utf-8")))


def test_every_example_is_in_the_manifest(example_files: list[str], manifest_names: list[str]) -> None:
    assert example_files == manifest_names


def test_example_matches_schema(example_name: str, example: LoadExample, schema_errors: SchemaErrors) -> None:
    data, ref, _ = example(example_name)
    assert schema_errors(ref, data) == []


def test_example_round_trips_through_model(example_name: str, example: LoadExample) -> None:
    data, _, model = example(example_name)
    assert model.model_validate(data).to_json() == data


def test_steps_are_typed_by_kind_and_get_defaults(example: LoadExample) -> None:
    agent = AgentDefinition.model_validate(example("agent-reader")[0])
    split, read_pages, _ = agent.steps
    assert isinstance(split, ToolStep) and isinstance(read_pages, AgentStep)
    assert split.max_concurrency == 4 and read_pages.max_concurrency == 8
    assert read_pages.receive_memory is True
    assert item_collections(agent.output_schema)["pages"].label == "page_type"


def test_event_data_and_memory_body_are_typed_by_kind(example: LoadExample) -> None:
    event = RunEvent.model_validate(example("run-event-model-call")[0])
    assert isinstance(event.typed_data(), ModelCallData)
    correction = MemoryItem.model_validate(example("memory-correction")[0])
    episode = MemoryItem.model_validate(example("memory-episode")[0])
    assert isinstance(correction.typed_body(), CorrectionBody)
    assert isinstance(episode.typed_body(), EpisodeBody)


def test_workflow_steps_are_typed_and_after_keeps_absent_apart_from_empty(example: LoadExample) -> None:
    data = example("application-appeal")[0]
    del data["steps"][1]["after"]
    application = ApplicationDefinition.model_validate(data)
    read, diagnoses, services, medications = application.steps
    assert (
        isinstance(read, WorkflowAgentStep) and read.agent.name == "reader" and read.agent.version == "1.0.0"
    )
    assert read.after == [] and diagnoses.after is None and services.after == ["read"]
    assert isinstance(medications, WorkflowAgentStep) and medications.memory_mode == "off"
    assert isinstance(services, WorkflowAgentStep) and services.memory_mode == "on"
    assert isinstance(diagnoses, WorkflowAgentStep) and diagnoses.feedback_policy is not None
    assert isinstance(application.output, dict)
