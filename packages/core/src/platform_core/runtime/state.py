"""Only JSON data crosses checkpoint boundaries. Services stay on the compiled graph."""

import operator
from typing import Annotated, Any, TypedDict


class Part(TypedDict):
    index: int
    value: Any


class State(TypedDict, total=False):
    input: dict[str, Any]
    steps: dict[str, Any]
    parts: Annotated[list[Part], operator.add]
    errors: Annotated[list[dict[str, Any]], operator.add]
    output: Any


class StepFailure(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.step_id: str | None = None


def resolve(state: State, value: Any, item: Any = None, index: int | None = None) -> Any:
    if not isinstance(value, str) or not value.startswith("$"):
        return value
    root, *path = value.split(".")
    roots: dict[str, Any] = {"$input": state["input"], "$steps": state.get("steps", {})}
    if index is not None:
        roots.update({"$item": item, "$index": index})
    result: Any = roots
    for field in (root, *path):
        if not isinstance(result, dict) or field not in result:
            raise StepFailure("bad_reference", f"Cannot resolve {value}")
        result = result[field]
    return result
