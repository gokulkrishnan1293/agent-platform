import pytest
from pydantic import BaseModel

from platform_core.registry import DuplicateTool, ToolContext, ToolRegistry, tool

from .fakes import REG, EchoIn, EchoOut, echo


def test_registers_definition_from_models() -> None:
    registered = REG.get("echo", "1.2.0")
    assert registered is not None and registered.fn is echo
    definition = registered.definition()
    assert definition.status == "active" and definition.tags == ["test"]
    assert definition.input_schema["required"] == ["text"]
    assert definition.output_schema["properties"]["text"]["type"] == "string"
    assert len(definition.code_hash) == 64 and registered.major == "1"


def test_refuses_bad_names_versions_and_signatures() -> None:
    reg = ToolRegistry()
    with pytest.raises(ValueError):
        tool(name="read.page", version="1.0.0", description="dots are not allowed", registry=reg)
    with pytest.raises(ValueError):
        tool(name="read_page", version="1", description="needs an exact version", registry=reg)

    def untyped(inp: dict, ctx: ToolContext) -> EchoOut:  # type: ignore[type-arg]
        return EchoOut(text="")

    with pytest.raises(TypeError):
        tool(name="untyped", version="1.0.0", description="input is not a model", registry=reg)(untyped)


def test_same_name_and_version_twice_is_refused() -> None:
    reg = ToolRegistry()
    first = tool(name="twice", version="1.0.0", description="registered twice", registry=reg)

    class Out(BaseModel):
        ok: bool

    def a(inp: EchoIn, ctx: ToolContext) -> Out:
        return Out(ok=True)

    def b(inp: EchoIn, ctx: ToolContext) -> Out:
        return Out(ok=False)

    first(a)
    with pytest.raises(DuplicateTool):
        first(b)
    assert [t.key for t in reg.all()] == ["twice@1.0.0"]
