"""Save-time validation of agent drafts: shape, schemas, references and types, registry lookups."""

from platform_core.authoring.validation.catalog import DraftCatalog, ToolInfo, resolve_tool_version
from platform_core.authoring.validation.problem import Problem, Severity, error, warning
from platform_core.authoring.validation.schema_view import SchemaView
from platform_core.authoring.validation.scope import RefOption
from platform_core.authoring.validation.validate import DraftReport, validate_draft

__all__ = [
    "DraftCatalog",
    "DraftReport",
    "Problem",
    "RefOption",
    "SchemaView",
    "Severity",
    "ToolInfo",
    "error",
    "resolve_tool_version",
    "validate_draft",
    "warning",
]
