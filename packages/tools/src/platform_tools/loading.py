"""Import every tool module so each `@tool` registers itself; a new tool file needs no list to update."""

import sys

from platform_core.registry import REGISTRY, ToolRegistry, import_all


def load() -> ToolRegistry:
    """The process-wide registry with every tool in this package registered."""
    import_all(sys.modules["platform_tools"])
    return REGISTRY
