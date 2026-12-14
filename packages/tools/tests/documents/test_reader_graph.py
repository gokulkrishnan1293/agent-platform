import asyncio

import platform_tools
from platform_core.definitions.agents import AgentDefinition
from platform_core.registry import ToolContext
from platform_core.runtime import build_graph, tool_executor

from ..conftest import SAMPLE, put_blob


def test_reader_graph_splits_and_reads_sample_in_order(ctx: ToolContext) -> None:
    reader = AgentDefinition.model_validate(
        {
            "name": "reader",
            "version": "1.0.0",
            "model": {},
            "input_schema": {"type": "object", "required": ["document"]},
            "output_schema": {"type": "array", "items": {"type": "object", "required": ["text", "page"]}},
            "steps": [
                {
                    "id": "split",
                    "type": "tool",
                    "tool": {"name": "split_document", "version": "1.0.0"},
                    "inputs": {"document": "$input.document"},
                },
                {
                    "id": "pages",
                    "type": "tool",
                    "tool": {"name": "read_page", "version": "1.0.0"},
                    "for_each": "$steps.split.pages",
                    "max_concurrency": 2,
                    "inputs": {"document_id": "$steps.split.document_id", "page": "$item.page"},
                },
            ],
        }
    )
    graph = build_graph(reader, tool_executor(platform_tools.load(), ctx))
    document = put_blob(ctx, SAMPLE.read_bytes())
    pages = asyncio.run(graph.ainvoke({"input": {"document": document}}))["output"]
    assert [page["page"] for page in pages] == list(range(1, 8))
    assert "Laboratory Results" in pages[4]["text"]
