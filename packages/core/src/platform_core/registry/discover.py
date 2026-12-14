"""Import every module under a package, so each `@tool` in it registers itself."""

import importlib
import pkgutil
from types import ModuleType


def import_all(package: ModuleType) -> list[str]:
    """The names of the modules imported, in order."""
    names = [info.name for info in pkgutil.walk_packages(package.__path__, prefix=f"{package.__name__}.")]
    for name in names:
        importlib.import_module(name)
    return names
