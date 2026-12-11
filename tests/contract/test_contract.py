from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
from tests.helpers import json_text, make_settings, mock_client, public_resolver, text_of

from wild_mcp_starter.config import Settings
from wild_mcp_starter.server import build_server

CONTRACT = Path(__file__).with_name("cases.json")


def load_contract() -> dict[str, Any]:
    return json.loads(CONTRACT.read_text(encoding="utf-8"))


def response_for(case: dict[str, Any]) -> httpx.Response:
    mock = case.get("mockHttp", {})
    status = mock.get("status", 200)
    headers: dict[str, str] = {}
    if "contentType" in mock:
        headers["content-type"] = mock["contentType"]
    if "location" in mock:
        headers["location"] = mock["location"]
    return httpx.Response(status, text=mock.get("body"), headers=headers)


async def run_contract_case(case: dict[str, Any]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if case.get("mockHttp", {}).get("timeout"):
            raise httpx.ReadTimeout("fixture timeout", request=request)
        return response_for(case)

    settings: Settings = make_settings(
        mcp_request_timeout_ms=100 if case.get("mockHttp", {}).get("timeout") else 5000,
    )
    server = build_server(
        settings,
        resolver=public_resolver,
        http_client_factory=mock_client(handler),
    )

    from mcp import Client

    async with Client(server) as client:
        result = await client.call_tool(case["tool"], case["input"])

    expected = case["expect"]
    assert result.is_error is expected["isError"]
    if expected["isError"]:
        assert json_text(result)["code"] == expected["errorCode"]
    else:
        if "text" in expected:
            assert text_of(result) == expected["text"]
        if "structured" in expected:
            assert result.structured_content is not None
            for key, value in expected["structured"].items():
                assert result.structured_content[key] == value


async def test_contract_tools_and_cases() -> None:
    contract = load_contract()
    from mcp import Client

    server = build_server(make_settings(), resolver=public_resolver)
    async with Client(server) as client:
        tools = await client.list_tools()
        assert sorted(tool.name for tool in tools.tools) == sorted(contract["tools"])

    for case in contract["cases"]:
        await run_contract_case(case)
