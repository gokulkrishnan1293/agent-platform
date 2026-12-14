"""Small tools for registry tests, registered on a private registry."""

import asyncio
import time

from pydantic import BaseModel

from platform_core.registry import ToolContext, ToolError, ToolRegistry, tool

REG = ToolRegistry()


class EchoIn(BaseModel):
    text: str
    times: int = 1


class EchoOut(BaseModel):
    text: str


@tool(name="echo", version="1.2.0", description="Repeat the text; for tests.", tags=["test"], registry=REG)
def echo(inp: EchoIn, ctx: ToolContext) -> EchoOut:
    ctx.log("echoing", times=inp.times)
    return EchoOut(text=inp.text * inp.times)


@tool(name="slow", version="1.0.0", description="Sleeps past any deadline.", timeout_s=0.05, registry=REG)
async def slow(inp: EchoIn, ctx: ToolContext) -> EchoOut:
    await asyncio.sleep(1)
    return EchoOut(text=inp.text)


@tool(name="boom", version="1.0.0", description="Fails in two ways; for tests.", registry=REG)
def boom(inp: EchoIn, ctx: ToolContext) -> EchoOut:
    if inp.times == 0:
        raise ToolError("not_found", "nothing here")
    time.sleep(0)
    raise RuntimeError("unexpected")
