"""Contract test fixtures: the JSON Schemas in docs/contracts/ and the model each example maps to."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from platform_core.definitions.agents import AgentDefinition
from platform_core.definitions.applications import ApplicationDefinition
from platform_core.definitions.common import Contract
from platform_core.definitions.evals import EvalCase, EvalScoring
from platform_core.definitions.feedback import FeedbackPolicy, FeedbackRequest, ItemOutcome
from platform_core.definitions.memory import MemoryItem
from platform_core.definitions.runs import Run, RunEvent
from platform_core.definitions.skills import SkillVersion
from platform_core.definitions.tools import ToolDefinition

CONTRACTS = Path(__file__).resolve().parents[4] / "docs" / "contracts"
EXAMPLES = CONTRACTS / "examples"

MANIFEST: dict[str, tuple[str, type[Contract]]] = {
    "agent-reader": ("agent-definition.schema.json", AgentDefinition),
    "agent-diagnosis": ("agent-definition.schema.json", AgentDefinition),
    "application-appeal": ("application-definition.schema.json", ApplicationDefinition),
    "tool-read-page-map": ("tool-definition.schema.json", ToolDefinition),
    "skill-version": ("skill-version.schema.json", SkillVersion),
    "run": ("run.schema.json", Run),
    "run-tool-test": ("run.schema.json", Run),
    "run-workflow": ("run.schema.json", Run),
    "run-event-model-call": ("run-event.schema.json", RunEvent),
    "memory-correction": ("memory-item.schema.json", MemoryItem),
    "memory-episode": ("memory-item.schema.json", MemoryItem),
    "feedback-request": ("feedback.schema.json#/$defs/request", FeedbackRequest),
    "feedback-policy": ("feedback.schema.json#/$defs/policy", FeedbackPolicy),
    "feedback-item-outcome": ("feedback.schema.json#/$defs/item_outcome", ItemOutcome),
    "eval-case": ("eval-case.schema.json#/$defs/case", EvalCase),
    "eval-scoring": ("eval-case.schema.json#/$defs/scoring", EvalScoring),
}
"""Every file in examples/: its schema (or $def) and its model."""

Example = tuple[dict[str, Any], str, type[Contract]]
"""A loaded example with its schema ref and model."""


def schema_files() -> list[Path]:
    return sorted(CONTRACTS.glob("*.schema.json"))


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """Parametrize `schema_path` over every schema and `example_name` over every manifest entry."""
    if "schema_path" in metafunc.fixturenames:
        metafunc.parametrize("schema_path", schema_files(), ids=lambda path: path.name)
    if "example_name" in metafunc.fixturenames:
        metafunc.parametrize("example_name", sorted(MANIFEST))


@pytest.fixture(scope="session")
def example_files() -> list[str]:
    return sorted(path.stem for path in EXAMPLES.glob("*.json"))


@pytest.fixture(scope="session")
def manifest_names() -> list[str]:
    return sorted(MANIFEST)


@pytest.fixture(scope="session")
def example() -> Callable[[str], Example]:
    """A fresh copy of an example, with its schema ref and model."""

    def load(name: str) -> Example:
        ref, model = MANIFEST[name]
        return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8")), ref, model

    return load


@pytest.fixture(scope="session")
def schema_errors() -> Callable[[str, Any], list[str]]:
    """Errors from validating an instance against a schema ref, e.g. `feedback.schema.json#/$defs/policy`."""
    schemas = [json.loads(path.read_text(encoding="utf-8")) for path in schema_files()]
    registry: Registry[Any] = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in schemas
    )

    def errors(ref: str, instance: Any) -> list[str]:
        validator = Draft202012Validator(
            {"$ref": ref}, registry=registry, format_checker=Draft202012Validator.FORMAT_CHECKER
        )
        return [error.message for error in validator.iter_errors(instance)]

    return errors
