from __future__ import annotations

import hmac


def bearer_matches(header: str | None, expected: str) -> bool:
    if header is None:
        return False
    prefix = "Bearer "
    if not header.startswith(prefix):
        return False
    received = header[len(prefix) :]
    if len(received) != len(expected):
        return False
    return hmac.compare_digest(received, expected)
