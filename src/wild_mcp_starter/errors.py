from __future__ import annotations

import json
from enum import StrEnum
from typing import TYPE_CHECKING

from mcp.types import CallToolResult, TextContent

if TYPE_CHECKING:
    from collections.abc import Mapping


class ErrorCode(StrEnum):
    INVALID_INPUT = "INVALID_INPUT"
    NOT_FOUND = "NOT_FOUND"
    BLOCKED = "BLOCKED"
    TIMEOUT = "TIMEOUT"
    UPSTREAM_ERROR = "UPSTREAM_ERROR"
    INTERNAL = "INTERNAL"


class ToolError(Exception):
    def __init__(self, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def error_payload(code: ErrorCode, message: str) -> dict[str, str]:
    return {"code": code.value, "message": message}


def error_result(error: Exception) -> CallToolResult:
    if isinstance(error, ToolError):
        code, message = error.code, error.message
    else:
        code, message = ErrorCode.INTERNAL, "An unexpected error occurred"
    return CallToolResult(
        content=[
            TextContent(
                type="text", text=json.dumps(error_payload(code, message), ensure_ascii=False)
            )
        ],
        is_error=True,
    )


def error_from_code(code: str, message: str) -> CallToolResult:
    try:
        parsed = ErrorCode(code)
    except ValueError:
        parsed = ErrorCode.INTERNAL
    return error_result(ToolError(parsed, message))


def safe_error_message(error: Exception) -> str:
    if isinstance(error, ToolError):
        return error.message
    return "An unexpected error occurred"


def payload_from_result(result: CallToolResult) -> Mapping[str, object]:
    """Read the structured payload from a tool result for tests and hosts."""

    return result.structured_content or {}
