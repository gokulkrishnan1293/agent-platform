"""The feedback policy's mapper: an ordinary tool that turns the application's final answer into the agent's
output contract (docs/09-applications.md#feedback-policy)."""

from typing import Any

from jsonschema import Draft202012Validator

import platform_tools
from platform_core.definitions.common import ToolRef
from platform_core.registry import Deadline, RegisteredTool, ToolContext, ToolError, call_tool
from platform_core.storage import ObjectStore
from platform_db.repositories.feedback import FeedbackWork


class MappingFailed(Exception):
    pass


def _semver(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def resolve(ref: ToolRef) -> RegisteredTool | None:
    """An exact version, or the newest version of the named major."""
    tools = [t for t in platform_tools.load().all() if t.name == ref.name]
    if "." in ref.version:
        return next((t for t in tools if t.version == ref.version), None)
    found = sorted((t for t in tools if t.major == ref.version), key=lambda t: _semver(t.version))
    return found[-1] if found else None


async def mapped_answer(work: FeedbackWork, store: ObjectStore) -> dict[str, Any] | None:
    """None when there is nothing to map; otherwise the mapped answer, checked against the output contract
    unless the feedback is partial (a partial answer need not hold every required field)."""
    mapper = work.policy.mapper if work.policy else None
    if mapper is None or work.mapped:
        return None
    tool = resolve(mapper)
    if tool is None:
        raise MappingFailed(f"no mapper tool {mapper.name}@{mapper.version}")
    context = ToolContext(work.run_id, store, Deadline.after(tool.timeout_s), work.scope.application_id)
    try:
        result = await call_tool(tool, work.final, context)
    except ToolError as error:
        if error.code in ("invalid_input", "invalid_output"):
            raise MappingFailed(f"{tool.key}: {error}") from error
        raise
    if not work.partial:
        schema = work.definition.output_schema
        error = next(Draft202012Validator(schema).iter_errors(result.output), None)
        if error:
            raise MappingFailed(f"mapped answer {error.json_path}: {error.message}")
    return result.output
