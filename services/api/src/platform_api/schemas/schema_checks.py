"""Request and response models for POST /schemas/validate."""

from typing import Any

from pydantic import BaseModel


class SchemaCheckRequest(BaseModel):
    json_schema: dict[str, Any]
    instance: Any


class SchemaIssue(BaseModel):
    path: str
    """Dot path to the offending value; empty for the root."""
    message: str


class SchemaCheckOut(BaseModel):
    schema_valid: bool
    """Whether `json_schema` is itself valid JSON Schema."""
    valid: bool
    """Whether `instance` validates against it."""
    issues: list[SchemaIssue]
