from __future__ import annotations

import httpx
import pytest

from wild_mcp_starter.http import build_http_app
from wild_mcp_starter.server import build_server

from .helpers import make_settings

TOKEN = "test-token-with-at-least-32-characters"


async def test_health_and_auth() -> None:
    settings = make_settings(mcp_auth_token=TOKEN, mcp_rate_limit_max=100)
    app = build_http_app(settings, build_server(settings))
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1") as client:
        health = await client.get("/healthz")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}

        denied = await client.post("/mcp")
        assert denied.status_code == 401
        assert denied.headers["www-authenticate"] == "Bearer"

        bad_origin = await client.post(
            "/mcp",
            headers={"origin": "http://evil.example", "authorization": f"Bearer {TOKEN}"},
        )
        assert bad_origin.status_code == 403

        bad_host = await client.post(
            "/mcp",
            headers={"host": "evil.example", "authorization": f"Bearer {TOKEN}"},
        )
        assert bad_host.status_code == 403


async def test_rate_limit() -> None:
    settings = make_settings(mcp_auth_token=TOKEN, mcp_rate_limit_max=1)
    app = build_http_app(settings, build_server(settings))
    transport = httpx.ASGITransport(app=app)
    headers = {"authorization": f"Bearer {TOKEN}"}
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1") as client:
        first = await client.post("/mcp", headers={"authorization": "Bearer invalid"})
        assert first.status_code == 401
        second = await client.post("/mcp", headers=headers)
        assert second.status_code == 429


def test_non_loopback_requires_token() -> None:
    settings = make_settings(mcp_http_host="0.0.0.0", mcp_auth_token=None)
    with pytest.raises(ValueError, match="MCP_AUTH_TOKEN"):
        build_http_app(settings, build_server(settings))


async def test_bearer_token_is_not_accepted_from_query() -> None:
    settings = make_settings(mcp_auth_token=TOKEN, mcp_rate_limit_max=100)
    app = build_http_app(settings, build_server(settings))
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1") as client:
        response = await client.post("/mcp?token=invalid")
        assert response.status_code == 401
