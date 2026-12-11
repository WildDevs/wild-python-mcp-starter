from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple

from ..errors import ErrorCode, ToolError

NOTE_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]*$", re.IGNORECASE)
HEADING = re.compile(r"^#\s+(.+)$", re.MULTILINE)


class Note(NamedTuple):
    name: str
    title: str
    body: str


def _within(root: Path, candidate: Path) -> bool:
    try:
        candidate.relative_to(root)
    except ValueError:
        return False
    return True


def read_note(root: Path, name: str, max_bytes: int) -> Note:
    if not NOTE_NAME.fullmatch(name):
        raise ToolError(
            ErrorCode.BLOCKED,
            "Note names may contain only letters, digits, hyphens and underscores",
        )

    try:
        canonical_root = root.resolve(strict=True)
    except OSError:
        raise ToolError(ErrorCode.NOT_FOUND, "Notes directory not found") from None

    candidate = (canonical_root / f"{name}.md").resolve(strict=False)
    if not _within(canonical_root, candidate):
        raise ToolError(ErrorCode.BLOCKED, "The note path leaves the notes directory")

    try:
        resolved = candidate.resolve(strict=True)
    except OSError:
        raise ToolError(ErrorCode.NOT_FOUND, "Note not found") from None

    if not _within(canonical_root, resolved):
        raise ToolError(ErrorCode.BLOCKED, "The note path leaves the notes directory")
    if not resolved.is_file():
        raise ToolError(ErrorCode.NOT_FOUND, "Note not found")

    try:
        size = resolved.stat().st_size
    except OSError:
        raise ToolError(ErrorCode.NOT_FOUND, "Note not found") from None
    if size > max_bytes:
        raise ToolError(ErrorCode.BLOCKED, "Note exceeds the output limit")

    try:
        body = resolved.read_text(encoding="utf-8")
    except OSError:
        raise ToolError(ErrorCode.INTERNAL, "The note could not be read") from None

    heading = HEADING.search(body)
    return Note(name=name, title=heading.group(1).strip() if heading else name, body=body)
