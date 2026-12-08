"""Calendar MCP Server.

Tool registration is controlled by the USE_INDIVIDUAL_TOOLS environment variable:
- USE_INDIVIDUAL_TOOLS=true: 5 individual tools for UI display
- USE_INDIVIDUAL_TOOLS unset/false (default): 2 meta-tools for LLM agents

Meta-tools:
| Tool            | Actions                                       |
|-----------------|-----------------------------------------------|
| calendar        | list, read, create, update, delete            |
| calendar_schema | Get JSON schema for any input/output model    |

Individual tools:
- list_events, read_event, create_event, update_event, delete_event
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
    "calendar-server",
    instructions="Calendar event management using iCalendar (.ics) in a sandboxed directory. Create, read, update, delete, and list events; supports recurrence, attendees, reminders, and time zones. No external calendar APIs. Use for scheduling, meeting management, and training agents on calendar workflows.",
)
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=True))
mcp.add_middleware(RetryMiddleware())
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(ValidationErrorSanitizerMiddleware())
mcp.add_middleware(EnvelopeCompatMiddleware(mcp))

# Mutually exclusive: USE_INDIVIDUAL_TOOLS gets individual tools, otherwise meta-tools
if os.getenv("USE_INDIVIDUAL_TOOLS", "").lower() in ("true", "1", "yes"):
    # Register individual tools (5 tools for UI)
    from models.calendar import CalendarOutputEvent, EventListResponse, EventResponse
    from tools.create_event import create_event
    from tools.delete_event import delete_event
    from tools.list_events import list_events
    from tools.read_event import read_event
    from tools.update_event import update_event
    from utils.structured import output_schema, structured_tool

    # Each tool keeps returning the exact text it always has; structured_tool
    # adds that text's response model as structuredContent (see
    # utils/structured.py), declared below as the tool's outputSchema.
    for tool_fn, response_model in (
        (list_events, EventListResponse),
        (read_event, CalendarOutputEvent),
        (create_event, EventResponse),
        (update_event, EventResponse),
        (delete_event, EventResponse),
    ):
        mcp.tool(structured_tool(tool_fn), output_schema=output_schema(response_model))
else:
    # Register meta-tools (2 tools instead of 5)
    from tools._meta_tools import calendar, calendar_schema

    mcp.tool(calendar)
    mcp.tool(calendar_schema)


async def _flatten_tool_schemas():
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
        output = getattr(canonical, "output_schema", None)
        if isinstance(output, dict):
            flattened_output = flatten_schema(output)
            output.clear()
            output.update(flattened_output)


try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.run(_flatten_tool_schemas())

if __name__ == "__main__":
    # Set up error injection middleware (reads from /.apps_data/calendar-server/.config/injected_errors.json)
    setup_error_injection(mcp)

    transport = os.getenv("MCP_TRANSPORT", "http").lower()
    if transport == "http":
        port = int(os.getenv("MCP_PORT", "5000"))
        mcp.run(transport="http", host="0.0.0.0", port=port)
    else:
        mcp.run(transport="stdio")
