"""PDF MCP Server.

Tool registration is controlled by the USE_INDIVIDUAL_TOOLS environment variable:
- USE_INDIVIDUAL_TOOLS=true: 5 individual tools for UI display
- USE_INDIVIDUAL_TOOLS unset/false (default): 2 meta-tools for LLM agents

Meta-tools:
| Tool       | Actions                                                    |
|------------|------------------------------------------------------------|
| pdf        | help, create, read_pages, read_image, page_as_image, search|
| pdf_schema | Get JSON schema for any input/output model                 |

Individual tools:
- create_pdf
- read_pdf_pages
- read_image
- read_page_as_image
- search_pdf
"""

import asyncio
import os

from fastmcp import FastMCP
from fastmcp.server.middleware.error_handling import (
    ErrorHandlingMiddleware,
    RetryMiddleware,
)
from middleware.actor import PathModeActorMiddleware
from middleware.envelope_compat import EnvelopeCompatMiddleware
from middleware.injected_errors import setup_error_injection
from middleware.logging import LoggingMiddleware
from middleware.validation_error_sanitizer import ValidationErrorSanitizerMiddleware
from utils.schema import flatten_schema

mcp = FastMCP(
    "pdf-server",
    instructions="PDF processing in a sandboxed directory: extract text and images, search text, render pages as images, detect strikethrough, and create PDFs from structured blocks (paragraphs, headings, lists, tables, page breaks). Use for document analysis, report generation, and search.",
)
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=True))
mcp.add_middleware(RetryMiddleware())
mcp.add_middleware(LoggingMiddleware())
# ActorMiddleware subclass: also honors EXPOSE_PHYSICAL_PATHS.
mcp.add_middleware(PathModeActorMiddleware())
mcp.add_middleware(ValidationErrorSanitizerMiddleware())
mcp.add_middleware(EnvelopeCompatMiddleware(mcp))

# Register error injection middleware (no-op if no config file present)
setup_error_injection(mcp)

# Mutually exclusive: USE_INDIVIDUAL_TOOLS gets individual tools, otherwise meta-tools
if os.getenv("USE_INDIVIDUAL_TOOLS", "").lower() in ("true", "1", "yes"):
    # Register individual tools (5 tools for UI)
    from models.pdf_read import ReadPdfPagesResult
    from tools.create_pdf import CreatePdfResult, create_pdf
    from tools.read_image import read_image
    from tools.read_page_as_image import read_page_as_image
    from tools.read_pdf_pages import read_pdf_pages
    from tools.search_pdf import SearchResult, search_pdf
    from utils.structured_output import output_schema, structured_tool

    # Text tools go through structured_tool: the text content block is exactly
    # what the function returns, and the same facts are published as typed
    # structuredContent under the declared outputSchema. The two image tools
    # return image content and are registered as-is.
    mcp.tool(structured_tool(create_pdf), output_schema=output_schema(CreatePdfResult))
    mcp.tool(
        structured_tool(read_pdf_pages),
        output_schema=output_schema(ReadPdfPagesResult),
    )
    mcp.tool(read_image)
    mcp.tool(read_page_as_image)
    mcp.tool(structured_tool(search_pdf), output_schema=output_schema(SearchResult))
else:
    # Register meta-tools (2 tools instead of 5)
    from tools._meta_tools import pdf, pdf_schema

    mcp.tool(pdf)
    mcp.tool(pdf_schema)


async def _flatten_tool_schemas():
    for tool in await mcp.list_tools():
        # Flatten the canonical registered tool's cached schema dicts in place.
        # ``list_tools()`` hands back fresh wrappers whose ``parameters`` /
        # ``output_schema`` are *copies*, so we resolve the canonical tool via
        # ``get_tool`` and clear+update its dicts — that cached copy is what
        # every later ``list_tools()`` is regenerated from, and the mutation
        # persists across event loops. This is what actually flattens tool
        # inputs whose fields reference nested models (which the per-model
        # ``json_schema_extra`` hook cannot flatten on its own, since it bails
        # when the model contains ``$ref``s without seeing the top-level
        # ``$defs``).
        canonical = await mcp.get_tool(tool.name)
        params = getattr(canonical, "parameters", None)
        if isinstance(params, dict):
            flattened_params = flatten_schema(params)
            params.clear()
            params.update(flattened_params)
        output = getattr(canonical, "output_schema", None)
        if isinstance(output, dict):
            flattened_output = flatten_schema(output)
            output.clear()
            output.update(flattened_output)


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
    transport = os.getenv("MCP_TRANSPORT", "http").lower()
    if transport == "http":
        port = int(os.getenv("MCP_PORT", "5000"))
        mcp.run(transport="http", host="0.0.0.0", port=port)
    else:
        mcp.run(transport="stdio")
