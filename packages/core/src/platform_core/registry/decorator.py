"""The `@tool` decorator: registers a function with its pydantic input and output models."""

import inspect
import re
from collections.abc import Callable, Sequence
from typing import Any, Literal, TypeVar, get_type_hints

from pydantic import BaseModel

from platform_core.registry.code_hash import code_hash
from platform_core.registry.registered_tool import RegisteredTool
from platform_core.registry.registry import REGISTRY, ToolRegistry

F = TypeVar("F", bound=Callable[..., Any])
_NAME = re.compile(r"^[a-z][a-z0-9_]*$")
_SEMVER = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


def _models(fn: Callable[..., Any]) -> tuple[type[BaseModel], type[BaseModel]]:
    hints = get_type_hints(fn)
    params = list(inspect.signature(fn).parameters)
    if len(params) != 2:
        raise TypeError(f"{fn.__name__} must take (inp, ctx)")
    inp, out = hints.get(params[0]), hints.get("return")
    for model in (inp, out):
        if not (isinstance(model, type) and issubclass(model, BaseModel)):
            raise TypeError(f"{fn.__name__}: input and return must be pydantic models")
    return inp, out  # type: ignore[return-value]


def tool(
    *,
    name: str,
    version: str,
    description: str,
    tags: Sequence[str] = (),
    side_effects: Literal["none", "external"] = "none",
    deprecated: bool = False,
    timeout_s: float = 30.0,
    registry: ToolRegistry = REGISTRY,
) -> Callable[[F], F]:
    """Register `fn(inp: In, ctx: ToolContext) -> Out` as `name@version`; returns `fn` unchanged."""
    if not _NAME.match(name) or len(name) > 80:
        raise ValueError(f"tool name {name!r} must match ^[a-z][a-z0-9_]*$")
    if not _SEMVER.match(version):
        raise ValueError(f"tool version {version!r} must be semver")
    if len(description) < 10:
        raise ValueError("a tool description says what it returns and when to use it")

    def register(fn: F) -> F:
        input_model, output_model = _models(fn)
        registry.add(
            RegisteredTool(
                name=name,
                version=version,
                description=description,
                fn=fn,
                input_model=input_model,
                output_model=output_model,
                code_hash=code_hash(fn),
                is_async=inspect.iscoroutinefunction(fn),
                tags=tuple(tags),
                side_effects=side_effects,
                deprecated=deprecated,
                timeout_s=timeout_s,
            )
        )
        return fn

    return register
