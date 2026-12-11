from __future__ import annotations

import pytest

from wild_mcp_starter.errors import ToolError
from wild_mcp_starter.security.urls import is_public_address, validate_http_url


async def public(host: str) -> tuple[str, ...]:
    return ("93.184.216.34",)


async def loopback(host: str) -> tuple[str, ...]:
    return ("127.0.0.1",)


async def test_public_url_is_accepted() -> None:
    url = await validate_http_url("https://example.com/path", ("example.com",), public)
    assert url == "https://example.com/path"


async def test_http_credentials_and_ports_are_blocked() -> None:
    for url in (
        "http://example.com/",
        "https://user:pass@example.com/",
        "https://example.com:8443/",
        "https://evil.example/",
    ):
        with pytest.raises(ToolError) as error:
            await validate_http_url(url, ("example.com",), public)
        assert error.value.code.value == "BLOCKED"


async def test_private_resolution_is_blocked() -> None:
    with pytest.raises(ToolError) as error:
        await validate_http_url("https://example.com/", ("example.com",), loopback)
    assert error.value.code.value == "BLOCKED"


def test_address_ranges() -> None:
    assert is_public_address("93.184.216.34")
    for address in ("127.0.0.1", "10.0.0.1", "169.254.1.1", "::1", "fc00::1", "224.0.0.1"):
        assert not is_public_address(address)
