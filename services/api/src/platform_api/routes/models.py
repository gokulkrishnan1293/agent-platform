"""GET /models: the models the LiteLLM proxy lists, for the builder's model picker."""

from dataclasses import asdict

from fastapi import APIRouter

from platform_api.deps import Models
from platform_api.schemas.models import ModelsOut

router = APIRouter(prefix="/models", tags=["models"])


@router.get("", response_model=ModelsOut)
def read_models(catalog: Models) -> ModelsOut:
    return ModelsOut.model_validate(asdict(catalog.list()))
