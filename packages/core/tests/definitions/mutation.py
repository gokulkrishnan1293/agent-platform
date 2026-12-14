"""Mutations that make an example invalid, for the invalid-variant tests."""

from collections.abc import Callable
from typing import Any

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
