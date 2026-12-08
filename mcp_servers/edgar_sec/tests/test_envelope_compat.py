"""Meta-tools must accept arguments sent flat, not only inside "request" (#193).

Agents often send ``{"action": ...}`` instead of ``{"request": {"action": ...}}``.
Without EnvelopeCompatMiddleware the server answered
"request: Missing required argument; action: Unexpected keyword argument".
The server is booted in a fresh interpreter because its tool set is fixed
when main.py is imported.
"""

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parents[1] / "mcp_servers" / "edgar_sec"

TOOL = "edgar_lookup"
ARGS = {"action": "health"}

_DRIVER = textwrap.dedent(
    """
    import asyncio, json, sys
    from fastmcp import Client
    import main
    main.main()  # MCP_UI_GEN=true: full setup (incl. middleware), no server start

    async def run(calls):
        results = []
        async with Client(main.mcp) as client:
            for args in calls:
                r = await client.call_tool('edgar_lookup', args, raise_on_error=False)
                text = r.content[0].text if r.content else ""
                results.append({"is_error": r.is_error, "text": text})
        return results

    print("@@" + json.dumps(asyncio.run(run(json.loads(sys.argv[1])))))
    """
)


def _call(calls, tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "USE_INDIVIDUAL_TOOLS"}
    env.update({"EDGAR_OFFLINE_MODE": "true", "MCP_UI_GEN": "true", "DISABLE_AUTH": "true"})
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


def test_flat_arguments_behave_like_nested_request(tmp_path):
    nested, flat = _call([{"request": ARGS}, ARGS], tmp_path)
    assert "Missing required argument" not in flat["text"], flat["text"]
    assert flat["is_error"] == nested["is_error"]
    assert json.loads(flat["text"])["action"] == json.loads(nested["text"])["action"]
