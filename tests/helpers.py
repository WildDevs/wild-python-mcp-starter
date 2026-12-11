from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from mcp import Client
from mcp.types import CallToolResult, TextContent

from wild_mcp_starter.config import Settings
from wild_mcp_starter.server import build_server

ROOT = Path(__file__).resolve().parent.parent
NOTES = ROOT / "notes"
PUBLIC_ADDRESS = "93.184.216.34"


def make_settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "notes_dir": str(NOTES),
        "mcp_http_allowlist": "example.com",
    }
    values.update(overrides)
    return Settings(**values)


async def public_resolver(host: str) -> tuple[str, ...]:
    return (PUBLIC_ADDRESS,)


def text_of(result: CallToolResult) -> str:
    content = result.content
    if not content:
        return ""
    first = content[0]
    return first.text if isinstance(first, TextContent) else ""


async def call(server: Any, name: str, arguments: dict[str, Any]) -> CallToolResult:
    async with Client(server) as client:
        return await client.call_tool(name, arguments)


def json_text(result: CallToolResult) -> dict[str, Any]:
    return json.loads(text_of(result))


def mock_client(handler: Any) -> Any:
    def factory() -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.MockTransport(handler),
            follow_redirects=False,
        )

    return factory


@pytest.fixture
def server() -> Any:
    return build_server(make_settings(), resolver=public_resolver)
