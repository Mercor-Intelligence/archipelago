"""Docs MCP Server.

Tool registration is controlled by the USE_INDIVIDUAL_TOOLS environment variable:
- USE_INDIVIDUAL_TOOLS=true: 15 individual tools for UI display
- USE_INDIVIDUAL_TOOLS unset/false (default): 2 meta-tools for LLM agents

Meta-tools:
| Tool        | Actions                                                              |
|-------------|----------------------------------------------------------------------|
| docs        | help, create, delete, overview, read_content, read_image, add_text,  |
|             | edit_text, delete_text, add_image, modify_image, format,             |
|             | header_footer, page_margins, page_orientation, comments              |
| docs_schema | Get JSON schema for any input/output model                           |

Individual tools:
- create_document, delete_document, get_document_overview, read_document_content
- read_image, add_content_text, edit_content_text, delete_content_text
- add_image, modify_image, apply_formatting, header_footer, page_margins
- page_orientation, comments
"""

import asyncio
import os
from typing import Any

from fastmcp import FastMCP
from fastmcp.server.middleware.error_handling import (
    ErrorHandlingMiddleware,
    RetryMiddleware,
)
from mcp_actor.paths import ActorMiddleware
from mcp_schema import flatten_schema
from middleware.envelope_compat import EnvelopeCompatMiddleware
from middleware.injected_errors import setup_error_injection
from middleware.logging import LoggingMiddleware
from middleware.union_merge import UnionMergeMiddleware
from middleware.validation_error_sanitizer import ValidationErrorSanitizerMiddleware
from pydantic import BaseModel
from utils.schema_unions import merge_object_unions

mcp = FastMCP(
    "docs-server",
    instructions="Word (.docx) documents in a sandboxed directory. Create, read, and edit documents; apply formatting; add or extract images; stable element identifiers (e.g. body.p.0) for precise edits. Use for document generation and editing.",
)
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=True))
mcp.add_middleware(RetryMiddleware())
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(ActorMiddleware())
mcp.add_middleware(ValidationErrorSanitizerMiddleware())
mcp.add_middleware(EnvelopeCompatMiddleware(mcp))
# Gemini has no oneOf: serve discriminated unions (content blocks) as one merged
# object node; runtime validation keeps the real union (ENV-501).
mcp.add_middleware(UnionMergeMiddleware())

# Mutually exclusive: USE_INDIVIDUAL_TOOLS gets individual tools, otherwise meta-tools
if os.getenv("USE_INDIVIDUAL_TOOLS", "").lower() in ("true", "1", "yes"):
    # Register individual tools (15 tools for UI)
    from tools.add_content_text import add_content_text
    from tools.add_image import add_image
    from tools.apply_formatting import apply_formatting
    from tools.comments import comments
    from tools.create_document import create_document
    from tools.delete_content_text import delete_content_text
    from tools.delete_document import delete_document
    from tools.edit_content_text import edit_content_text
    from tools.get_document_overview import get_document_overview
    from tools.header_footer import header_footer
    from tools.modify_image import modify_image
    from tools.page_margins import page_margins
    from tools.page_orientation import page_orientation
    from tools.read_document_content import read_document_content
    from tools.read_image import read_image
    from utils.models import (
        AddContentTextResponse,
        AddImageResponse,
        ApplyFormattingResponse,
        CommentsAddResponse,
        CommentsDeleteResponse,
        CommentsReadResponse,
        CreateDocumentResponse,
        DeleteContentTextResponse,
        DeleteDocumentResponse,
        EditContentTextResponse,
        GetDocumentOverviewResponse,
        HeaderFooterClearResponse,
        HeaderFooterLinkResponse,
        HeaderFooterReadResponse,
        HeaderFooterSetResponse,
        ModifyImageResponse,
        PageMarginsReadResponse,
        PageMarginsSetResponse,
        PageOrientationReadResponse,
        PageOrientationSetResponse,
        ReadDocumentContentResponse,
    )
    from utils.structured_output import output_schema_for, structured_tool

    # Text tools keep their exact text content and also publish a typed outputSchema
    # with matching structuredContent (success model(s) or {status: "error", error}).
    # read_image returns image content, so it keeps fastmcp's default handling (None).
    _individual_tools: list[tuple[Any, tuple[type[BaseModel], ...] | None]] = [
        (create_document, (CreateDocumentResponse,)),
        (delete_document, (DeleteDocumentResponse,)),
        (get_document_overview, (GetDocumentOverviewResponse,)),
        (read_document_content, (ReadDocumentContentResponse,)),
        (read_image, None),
        (add_content_text, (AddContentTextResponse,)),
        (edit_content_text, (EditContentTextResponse,)),
        (delete_content_text, (DeleteContentTextResponse,)),
        (add_image, (AddImageResponse,)),
        (modify_image, (ModifyImageResponse,)),
        (apply_formatting, (ApplyFormattingResponse,)),
        (
            header_footer,
            (
                HeaderFooterReadResponse,
                HeaderFooterSetResponse,
                HeaderFooterClearResponse,
                HeaderFooterLinkResponse,
            ),
        ),
        (page_margins, (PageMarginsReadResponse, PageMarginsSetResponse)),
        (page_orientation, (PageOrientationReadResponse, PageOrientationSetResponse)),
        (
            comments,
            (CommentsReadResponse, CommentsAddResponse, CommentsDeleteResponse),
        ),
    ]
    for _fn, _models in _individual_tools:
        if _models is None:
            mcp.tool(_fn)
        else:
            mcp.tool(structured_tool(_fn), output_schema=output_schema_for(*_models))
else:
    # Register meta-tools (2 tools instead of 15)
    from tools._meta_tools import docs, docs_schema

    mcp.tool(docs)
    mcp.tool(docs_schema)


async def _flatten_tool_schemas():
    # fastmcp 3.x ``list_tools()`` returns fresh Tool copies, so assigning to
    # their attributes never persists. Resolve the canonical registered tool
    # and mutate its cached schema dicts in place (the copies every later
    # ``list_tools()`` regenerates from) — the mercor-rls-pdf reference fix.
    for tool in await mcp.list_tools():
        canonical = await mcp.get_tool(tool.name)
        params = getattr(canonical, "parameters", None)
        if isinstance(params, dict):
            # flatten_schema collapses anyOf/$defs but passes oneOf through, so
            # merge discriminated unions first, while tags are still there (ENV-501).
            flattened = flatten_schema(merge_object_unions(params))
            params.clear()
            params.update(flattened)
        # Output schemas are served as-is (not flattened): Gemini only consumes input
        # schemas, and flattening collapses anyOf[X, null] — dropping the null branch or
        # forcing a list-form type array a strict MCP actuator rejects (client init fails at startup).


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
