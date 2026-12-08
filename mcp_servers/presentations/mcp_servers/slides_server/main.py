"""Slides MCP Server - Consolidated Meta-Tools Pattern.

Tool registration is controlled by the USE_INDIVIDUAL_TOOLS environment variable:
- USE_INDIVIDUAL_TOOLS=true: 12 individual tools for UI display
- USE_INDIVIDUAL_TOOLS unset/false (default): 2 meta-tools for LLM agents

Meta-tools:
| Tool          | Actions                                                              |
|---------------|----------------------------------------------------------------------|
| slides        | create, delete, add_slide, edit, add_image, modify_image,            |
|               | insert_chart, insert_table, read_range, read_deck, read_slide,       |
|               | read_image                                                           |
| slides_schema | Get JSON schema for any input/output model                           |

Individual tools:
- create_deck, delete_deck, add_slide, edit_slides
- add_image, modify_image, insert_chart, insert_table
- read_slides, read_completedeck, read_individualslide, read_image
"""

import asyncio
import os

from fastmcp import FastMCP
from fastmcp.server.middleware.error_handling import (
    ErrorHandlingMiddleware,
    RetryMiddleware,
)
from mcp_schema import flatten_schema
from middleware.envelope_compat import EnvelopeCompatMiddleware
from middleware.injected_errors import setup_error_injection
from middleware.logging import LoggingMiddleware
from middleware.validation_error_sanitizer import ValidationErrorSanitizerMiddleware

mcp = FastMCP(
    "slides-server",
    instructions="PowerPoint (.pptx) presentations in a sandboxed directory. Create decks, add/edit/delete slides, insert charts and tables, read content, extract images. Use for generating and editing presentations.",
)
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=True))
mcp.add_middleware(RetryMiddleware())
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(ValidationErrorSanitizerMiddleware())
mcp.add_middleware(EnvelopeCompatMiddleware(mcp))

# Mutually exclusive: USE_INDIVIDUAL_TOOLS gets individual tools, otherwise meta-tools
if os.getenv("USE_INDIVIDUAL_TOOLS", "").lower() in ("true", "1", "yes"):
    # Register individual tools (13 tools for UI)
    from tools.add_image import add_image
    from tools.add_shape import add_shape
    from tools.add_slide import add_slide
    from tools.create_slides import create_deck
    from tools.delete_slides import delete_deck
    from tools.edit_slides import edit_slides
    from tools.insert_chart import insert_chart
    from tools.insert_table import insert_table
    from tools.modify_image import modify_image
    from tools.read_completedeck import read_completedeck
    from tools.read_image import read_image
    from tools.read_individualslide import read_individualslide
    from tools.read_slides import read_slides

    mcp.tool(create_deck)
    mcp.tool(delete_deck)
    mcp.tool(add_slide)
    mcp.tool(edit_slides)
    mcp.tool(add_image)
    mcp.tool(modify_image)
    mcp.tool(insert_chart)
    mcp.tool(insert_table)
    mcp.tool(add_shape)
    mcp.tool(read_slides)
    mcp.tool(read_completedeck)
    mcp.tool(read_individualslide)
    mcp.tool(read_image)
else:
    # Register meta-tools (2 tools instead of 12)
    from tools._meta_tools import slides, slides_schema

    mcp.tool(slides)
    mcp.tool(slides_schema)


async def _flatten_tool_schemas() -> None:
    # fastmcp 3.x ``list_tools()`` returns fresh Tool copies, so assigning to
    # their attributes never persists. Resolve the canonical registered tool
    # and mutate its cached schema dicts in place (the copies every later
    # ``list_tools()`` regenerates from) — the mercor-rls-pdf reference fix.
    for tool in await mcp.list_tools():
        canonical = await mcp.get_tool(tool.name)
        params = getattr(canonical, "parameters", None)
        if isinstance(params, dict):
            flattened = flatten_schema(params)
            params.clear()
            params.update(flattened)


_flatten_tool_schemas_task: asyncio.Task[None] | None = None


def _log_flatten_task_error(task: asyncio.Task[None]) -> None:
    """Log background flatten errors without interrupting startup."""
    if task.cancelled():
        return
    try:
        task.result()
    except Exception as exc:
        import logging

        logging.getLogger(__name__).error(
            "Background schema flattening failed: %s", exc, exc_info=True
        )


try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    asyncio.run(_flatten_tool_schemas())
else:
    _flatten_tool_schemas_task = loop.create_task(_flatten_tool_schemas())
    _flatten_tool_schemas_task.add_done_callback(_log_flatten_task_error)


if __name__ == "__main__":
    setup_error_injection(mcp)
    transport = os.getenv("MCP_TRANSPORT", "http").lower()
    if transport == "http":
        port = int(os.getenv("MCP_PORT", "5000"))
        mcp.run(transport="http", host="0.0.0.0", port=port)
    else:
        mcp.run(transport="stdio")
