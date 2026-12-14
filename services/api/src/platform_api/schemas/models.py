"""Response model for GET /models (docs/12-api.md#registry)."""

from pydantic import BaseModel


class ModelsOut(BaseModel):
    available: bool
    models: list[str]
    """Ids exactly as the proxy lists them."""
    reason: str | None
    """Why there is no list; the builder then takes a typed model id."""
