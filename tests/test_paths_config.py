from __future__ import annotations

from pathlib import Path

import pytest

from wild_mcp_starter.config import load_settings
from wild_mcp_starter.errors import ToolError
from wild_mcp_starter.security.paths import read_note


def test_settings_parsing() -> None:
    settings = load_settings(
        {
            "MCP_TRANSPORT": "http",
            "MCP_HTTP_HOST": "0.0.0.0",
            "MCP_AUTH_TOKEN": "x" * 32,
            "MCP_HTTP_ALLOWLIST": "Example.com, api.example.com",
            "MCP_RATE_LIMIT_MAX": "3",
        }
    )
    assert settings.mcp_transport == "http"
    assert settings.mcp_http_host == "0.0.0.0"
    assert settings.http_allowlist == ("example.com", "api.example.com")
    assert settings.mcp_rate_limit_max == 3


def test_short_token_is_rejected() -> None:
    with pytest.raises(ValueError):
        load_settings({"MCP_AUTH_TOKEN": "short"})


def test_empty_token_is_unset() -> None:
    settings = load_settings({"MCP_AUTH_TOKEN": ""})
    assert settings.mcp_auth_token is None


def test_read_note_and_traversal(tmp_path: Path) -> None:
    (tmp_path / "welcome.md").write_text("# Welcome\n\nbody", encoding="utf-8")
    note = read_note(tmp_path, "welcome", 1024)
    assert note.title == "Welcome"
    assert note.body.endswith("body")

    with pytest.raises(ToolError) as error:
        read_note(tmp_path, "../secret", 1024)
    assert error.value.code.value == "BLOCKED"

    with pytest.raises(ToolError) as error:
        read_note(tmp_path, "missing", 1024)
    assert error.value.code.value == "NOT_FOUND"


def test_symlink_escape_is_blocked(tmp_path: Path) -> None:
    root = tmp_path / "notes"
    root.mkdir()
    outside = tmp_path / "outside.md"
    outside.write_text("# Secret", encoding="utf-8")
    (root / "leak.md").symlink_to(outside)

    with pytest.raises(ToolError) as error:
        read_note(root, "leak", 1024)
    assert error.value.code.value == "BLOCKED"
