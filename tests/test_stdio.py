from __future__ import annotations

import sys

from mcp import Client
from mcp.client.stdio import StdioServerParameters

from tests.helpers import ROOT, make_settings


async def test_stdio_subprocess() -> None:
    settings = make_settings()
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "wild_mcp_starter"],
        cwd=str(ROOT),
        env={
            "NOTES_DIR": settings.notes_dir,
            "MCP_HTTP_ALLOWLIST": "",
            "LOG_LEVEL": "CRITICAL",
        },
    )
    async with Client(params) as client:
        tools = await client.list_tools()
        assert [tool.name for tool in tools.tools] == [
            "echo",
            "get_time",
            "read_note",
            "http_get",
        ]
        result = await client.call_tool("echo", {"message": "over stdio"})
        assert result.content[0].text == "over stdio"  # type: ignore[union-attr]
