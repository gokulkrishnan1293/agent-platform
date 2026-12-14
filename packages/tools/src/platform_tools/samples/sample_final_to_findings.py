"""sample_final_to_findings@1: a feedback mapper from final codes to sample.coder's output contract."""

from pydantic import BaseModel

from platform_core.registry import ToolContext, tool


class FinalCode(BaseModel):
    code: str
    quote: str


class FinalAnswer(BaseModel):
    """The sample consuming system's format; other fields (such as `decision`) are ignored."""

    final_codes: list[FinalCode]


class Finding(BaseModel):
    code: str
    evidence: str


class Findings(BaseModel):
    findings: list[Finding]


@tool(
    name="sample_final_to_findings",
    version="1.0.0",
    description=(
        "Feedback mapper for the sample coder: turn a final answer's `final_codes` ({code, quote}) into "
        "`findings` ({code, evidence})."
    ),
    tags=["samples", "feedback mapper"],
)
def sample_final_to_findings(inp: FinalAnswer, ctx: ToolContext) -> Findings:
    return Findings(findings=[Finding(code=c.code, evidence=c.quote) for c in inp.final_codes])
