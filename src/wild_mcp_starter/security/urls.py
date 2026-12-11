from __future__ import annotations

import ipaddress
import socket
from collections.abc import Awaitable, Callable
from urllib.parse import urlsplit

from ..errors import ErrorCode, ToolError

type Resolver = Callable[[str], Awaitable[tuple[str, ...]]]


async def resolve_host(host: str) -> tuple[str, ...]:
    """Resolve a hostname to all addresses before the request is made."""

    import asyncio

    def lookup() -> tuple[str, ...]:
        infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        return tuple(sorted({str(info[4][0]) for info in infos}))

    return await asyncio.to_thread(lookup)


def is_public_address(value: str) -> bool:
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        return False
    return address.is_global and not address.is_multicast


def _blocked_hostname(host: str) -> bool:
    host = host.lower().rstrip(".")
    return (
        host == "localhost"
        or host.endswith(".localhost")
        or host.endswith(".local")
        or host.endswith(".internal")
        or host.endswith(".home.arpa")
    )


async def validate_http_url(raw: str, allowlist: tuple[str, ...], resolver: Resolver) -> str:
    try:
        parsed = urlsplit(raw)
        port = parsed.port
    except ValueError:
        raise ToolError(ErrorCode.INVALID_INPUT, "The URL is invalid") from None

    if parsed.scheme.lower() != "https":
        raise ToolError(ErrorCode.BLOCKED, "Only HTTPS URLs are allowed")
    if parsed.username is not None or parsed.password is not None:
        raise ToolError(ErrorCode.BLOCKED, "URLs with credentials are not allowed")
    if port not in (None, 443):
        raise ToolError(ErrorCode.BLOCKED, "Only the default HTTPS port is allowed")

    hostname = parsed.hostname
    if hostname is None or not hostname:
        raise ToolError(ErrorCode.INVALID_INPUT, "The URL has no hostname")
    hostname = hostname.lower().rstrip(".")
    if not allowlist:
        raise ToolError(ErrorCode.BLOCKED, "HTTP access is disabled")
    if hostname not in allowlist:
        raise ToolError(ErrorCode.BLOCKED, "Host is not allowlisted")
    if _blocked_hostname(hostname):
        raise ToolError(ErrorCode.BLOCKED, "Host is not allowed")

    try:
        addresses = await resolver(hostname)
    except OSError:
        raise ToolError(ErrorCode.UPSTREAM_ERROR, "The host could not be resolved") from None
    if not addresses:
        raise ToolError(ErrorCode.UPSTREAM_ERROR, "The host could not be resolved")
    if any(not is_public_address(address) for address in addresses):
        raise ToolError(ErrorCode.BLOCKED, "Host resolves to a non-public address")

    return parsed.geturl()
