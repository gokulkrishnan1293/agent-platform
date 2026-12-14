"""GET /tools, GET /tools/{name}, POST /tools/{name}/{version}/test (docs/12-api.md#registry)."""

from dataclasses import asdict

from fastapi import APIRouter
from sqlalchemy import select

from platform_api.deps import Db, Registry, Store, User
from platform_api.errors import ApiError
from platform_api.schemas.tools import (
    CatalogItem,
    RecentCallOut,
    ToolDetail,
    ToolVersionOut,
    TryRequest,
    TryResponse,
)
from platform_api.tool_tests import run_tool_test
from platform_db.models import Tool
from platform_db.repositories.tools import ToolVersionDetail, list_catalog, recent_calls, tool_versions

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("", response_model=list[CatalogItem])
def read_catalog(db: Db) -> list[CatalogItem]:
    return [CatalogItem.model_validate(asdict(row)) for row in list_catalog(db)]


@router.get("/{name}", response_model=ToolDetail)
def read_tool(name: str, db: Db) -> ToolDetail:
    versions = tool_versions(db, name)
    if not versions:
        raise ApiError(404, "tool_not_found", f"no tool named {name}")
    return ToolDetail(
        name=name,
        versions=[_version(v) for v in versions],
        recent_calls=[RecentCallOut.model_validate(asdict(c)) for c in recent_calls(db, name)],
    )


def _version(detail: ToolVersionDetail) -> ToolVersionOut:
    fields = {
        name: getattr(detail.tool, name) for name in ToolVersionOut.model_fields if name != "agents_using"
    }
    return ToolVersionOut(**fields, agents_using=detail.agents_using)


@router.post("/{name}/{version}/test", response_model=TryResponse)
def try_tool(
    name: str, version: str, body: TryRequest, db: Db, store: Store, registry: Registry, user: User
) -> TryResponse:
    tool = registry.get(name, version)
    status = db.scalar(select(Tool.status).where(Tool.name == name, Tool.version == version))
    if tool is None or status in (None, "missing"):
        raise ApiError(404, "tool_not_found", f"{name}@{version} is not an active tool")
    return TryResponse.model_validate(asdict(run_tool_test(db, store, tool, body.input, user)))
