"""Mail MCP Server.

Tool registration is controlled by the USE_INDIVIDUAL_TOOLS environment variable:
- USE_INDIVIDUAL_TOOLS=true (default): 7 individual tools for UI display
- USE_INDIVIDUAL_TOOLS=false: 2 meta-tools for LLM agents

Meta-tools:
| Tool        | Actions                                                       |
|-------------|---------------------------------------------------------------|
| mail        | list, read, search, send, reply, reply_all, forward           |
| mail_schema | Get JSON schema for any input/output model                    |

Individual tools:
- list_mails, read_mail, search_mail, send_mail
- reply_mail, reply_all_mail, forward_mail
"""

import asyncio
import os

from fastmcp import FastMCP
from fastmcp.server.middleware.error_handling import (
    ErrorHandlingMiddleware,
    RetryMiddleware,
)
from mcp_schema import flatten_schema
from middleware.injected_errors import setup_error_injection
from middleware.logging import LoggingMiddleware
from middleware.validation_error_sanitizer import ValidationErrorSanitizerMiddleware

mcp = FastMCP(
    "mail-server",
    instructions="Email stored in mbox format in a sandboxed directory. Send, read, list, search, reply, reply-all, and forward; threading via In-Reply-To/References. No external SMTP/IMAP. Use for email workflows and training agents on inbox management.",
)
mcp.add_middleware(ErrorHandlingMiddleware(include_traceback=True))
mcp.add_middleware(RetryMiddleware())
mcp.add_middleware(LoggingMiddleware())
mcp.add_middleware(ValidationErrorSanitizerMiddleware())

# Mutually exclusive: USE_INDIVIDUAL_TOOLS gets individual tools, otherwise meta-tools
if os.getenv("USE_INDIVIDUAL_TOOLS", "").lower() in ("true", "1", "yes"):
    # Register individual tools (7 tools for UI)
    from models.mail import MailListResponse, MailResponse, ReadMailResponse
    from tools.forward_mail import forward_mail
    from tools.list_mails import list_mails
    from tools.read_mail import read_mail
    from tools.reply_all_mail import reply_all_mail
    from tools.reply_mail import reply_mail
    from tools.search_mail import search_mail
    from tools.send_mail import send_mail
    from utils.structured import output_schema, structured_tool

    # Each tool keeps returning the exact text it always has; structured_tool
    # adds that text's response model as structuredContent (see
    # utils/structured.py), declared below as the tool's outputSchema.
    for tool_fn, response_model in (
        (list_mails, MailListResponse),
        (read_mail, ReadMailResponse),
        (search_mail, MailListResponse),
        (send_mail, MailResponse),
        (reply_mail, MailResponse),
        (reply_all_mail, MailResponse),
        (forward_mail, MailResponse),
    ):
        mcp.tool(structured_tool(tool_fn), output_schema=output_schema(response_model))
else:
    # Register meta-tools (2 tools instead of 7)
    from tools._meta_tools import mail, mail_schema

    mcp.tool(mail)
    mcp.tool(mail_schema)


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
        # Output schemas are served as-is (not flattened), as in docs_server.
        # flatten_schema rewrites ``X | None`` as ``{"type": "object",
        # "nullable": true}``; ``nullable`` is not JSON Schema, so the MCP
        # server's own output validation rejects every ``null`` it meets. The
        # ``mail`` meta-tool returns MailOutput with one populated branch and
        # the rest ``null``, so every call failed with "Output validation
        # error: None is not of type 'object'" -- after the action had run,
        # which made a sent mail look like a failure and invited a resend.
        # Gemini only consumes input schemas, so outputs need no flattening.


try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.run(_flatten_tool_schemas())

if __name__ == "__main__":
    setup_error_injection(mcp)
    transport = os.getenv("MCP_TRANSPORT", "http").lower()
    if transport == "http":
        port = int(os.getenv("MCP_PORT", "5000"))
        mcp.run(transport="http", host="0.0.0.0", port=port)
    else:
        mcp.run(transport="stdio")
