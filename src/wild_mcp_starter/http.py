from __future__ import annotations

import time
from dataclasses import dataclass
from typing import cast
from urllib.parse import urlsplit

from mcp.server import MCPServer
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from .config import Settings
from .security.auth import bearer_matches

LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


@dataclass
class _Window:
    count: int
    reset_at: float


class RateLimiter:
    def __init__(self, maximum: int, window_ms: int) -> None:
        self._maximum = maximum
        self._window_seconds = window_ms / 1000
        self._windows: dict[str, _Window] = {}

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        current = self._windows.get(key)
        if current is None or current.reset_at <= now:
            self._windows[key] = _Window(count=1, reset_at=now + self._window_seconds)
            return True
        if current.count >= self._maximum:
            return False
        current.count += 1
        return True


def _host_from_header(value: str | None) -> str | None:
    if value is None:
        return None
    try:
        parsed = urlsplit(f"//{value}")
        host = parsed.hostname
    except ValueError:
        return None
    return host.lower() if host else None


def _origin_hostname(value: str) -> str | None:
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
    except ValueError:
        return None
    return host.lower() if host else None


def _origin_allowed(origin: str | None, settings: Settings, loopback: bool) -> bool:
    if origin is None:
        return True
    normalized = origin.lower().rstrip("/")
    allowed = settings.allowed_origins
    if allowed:
        return normalized in allowed
    if loopback:
        hostname = _origin_hostname(origin)
        return hostname in LOOPBACK_HOSTS
    return False


class GuardMiddleware:
    def __init__(self, app: ASGIApp, settings: Settings, limiter: RateLimiter) -> None:
        self.app = app
        self.settings = settings
        self.limiter = limiter

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        if path == "/healthz":
            await JSONResponse({"status": "ok"})(scope, receive, send)
            return

        headers = {
            key.decode("latin-1").lower(): value.decode("latin-1")
            for key, value in scope.get("headers", [])
        }
        host = _host_from_header(headers.get("host"))
        loopback = self.settings.mcp_http_host in LOOPBACK_HOSTS
        allowed_hosts = set(self.settings.allowed_hosts)
        if not allowed_hosts:
            allowed_hosts = (
                set(LOOPBACK_HOSTS)
                if loopback
                else {
                    self.settings.mcp_http_host.lower(),
                    *LOOPBACK_HOSTS,
                }
            )
        if host not in allowed_hosts:
            await JSONResponse({"error": "invalid_host"}, status_code=403)(scope, receive, send)
            return

        if path != "/mcp":
            await JSONResponse({"error": "not_found"}, status_code=404)(scope, receive, send)
            return

        if not _origin_allowed(headers.get("origin"), self.settings, loopback):
            await JSONResponse({"error": "invalid_origin"}, status_code=403)(scope, receive, send)
            return

        client = scope.get("client")
        client_key = "unknown"
        if isinstance(client, tuple) and client:
            address = cast(object, client[0])
            if isinstance(address, str):
                client_key = address
        if not self.limiter.allow(client_key):
            await JSONResponse({"error": "rate_limited"}, status_code=429)(scope, receive, send)
            return

        if self.settings.mcp_auth_token is not None and not bearer_matches(
            headers.get("authorization"), self.settings.mcp_auth_token
        ):
            await JSONResponse(
                {"error": "unauthorized"},
                status_code=401,
                headers={"www-authenticate": "Bearer"},
            )(scope, receive, send)
            return

        await self.app(scope, receive, send)


def build_http_app(settings: Settings, server: MCPServer) -> ASGIApp:
    loopback = settings.mcp_http_host in LOOPBACK_HOSTS
    if not loopback and settings.mcp_auth_token is None:
        raise ValueError("MCP_AUTH_TOKEN is required when MCP_HTTP_HOST is not loopback")

    app = server.streamable_http_app(
        streamable_http_path="/mcp",
        max_request_body_size=settings.mcp_max_request_body_bytes,
        host=settings.mcp_http_host,
    )
    limiter = RateLimiter(settings.mcp_rate_limit_max, settings.mcp_rate_limit_window_ms)
    return GuardMiddleware(app, settings, limiter)


__all__ = ["LOOPBACK_HOSTS", "RateLimiter", "build_http_app"]
