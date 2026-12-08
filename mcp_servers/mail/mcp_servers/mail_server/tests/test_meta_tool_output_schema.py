"""The ``mail`` meta-tool must pass the MCP server's own output validation.

flatten_schema used to be applied to output schemas too. It rewrites
``X | None`` as ``{"type": "object", "nullable": true}``, and ``nullable`` is
not JSON Schema, so the server rejected every MailOutput (one populated branch,
the rest null) with "Output validation error: None is not of type 'object'".
The action had already run by then: a sent mail was reported as a failure.

Each test boots main.py in a fresh interpreter, because the tool set and the
mail data root are fixed when main.py is imported.
"""

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1]

_DRIVER = textwrap.dedent(
    """
    import asyncio, json, sys
    from fastmcp import Client
    import main

    async def run(calls):
        out = {"schema": None, "results": []}
        tool = await main.mcp.get_tool("mail")
        out["schema"] = tool.output_schema
        async with Client(main.mcp) as client:
            for args in calls:
                r = await client.call_tool("mail", args, raise_on_error=False)
                out["results"].append({
                    "is_error": r.is_error,
                    "text": r.content[0].text if r.content else "",
                })
        return out

    print("@@" + json.dumps(asyncio.run(run(json.loads(sys.argv[1])))))
    """
)


def _run_meta_mail(calls: list[dict], data_root: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if k != "USE_INDIVIDUAL_TOOLS"}
    env["APP_MAIL_DATA_ROOT"] = str(data_root)
    proc = subprocess.run(
        [sys.executable, "-c", _DRIVER, json.dumps(calls)],
        cwd=SERVER_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("@@")]
    assert lines, f"driver failed:\n{proc.stdout}\n{proc.stderr}"
    return json.loads(lines[-1][2:])


def _nullable_without_null(schema, path="$"):
    """Paths whose schema says nullable but whose type does not admit null."""
    found = []
    if isinstance(schema, dict):
        t = schema.get("type")
        admits_null = t is None or t == "null" or (isinstance(t, list) and "null" in t)
        if schema.get("nullable") is True and not admits_null:
            found.append(path)
        for key, sub in schema.items():
            if isinstance(sub, (dict, list)):
                found += _nullable_without_null(sub, f"{path}.{key}")
    elif isinstance(schema, list):
        for i, sub in enumerate(schema):
            found += _nullable_without_null(sub, f"{path}[{i}]")
    return found


def test_meta_tool_output_schema_admits_null_branches(tmp_path):
    out = _run_meta_mail([], tmp_path)
    assert out["schema"] is not None
    assert _nullable_without_null(out["schema"]) == []


def test_meta_tool_calls_succeed_and_send_is_not_reported_as_failure(tmp_path):
    send = {
        "action": "send",
        "from_email": "agent@example.com",
        "to_email": "someone@example.com",
        "subject": "Quarterly numbers",
        "body": "Attached.",
    }
    out = _run_meta_mail(
        [
            {"request": {"action": "help"}},
            {"request": send},
            {"request": {"action": "list"}},
        ],
        tmp_path,
    )
    help_result, send_result, list_result = out["results"]

    for result in out["results"]:
        assert not result["is_error"], result["text"]

    assert json.loads(help_result["text"])["help"]["tool_name"] == "mail"
    sent = json.loads(send_result["text"])["send"]
    assert sent["success"] is True
    listed = json.loads(list_result["text"])["list"]["mails"]
    assert [m["mail_id"] for m in listed] == [sent["mail_id"]]
