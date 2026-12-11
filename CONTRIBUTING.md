# Contributing

Issues and pull requests are welcome. Keep changes small and explain the
security impact when a change touches transport handling, path resolution,
outbound requests or authentication.

## Development

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
```

Add tests for behavior changes, especially for input validation and failure
paths. Keep the shared contract in `tests/contract/cases.json` identical to the
Node starter; a change to one is a change to both.

## Style

- Python 3.12+ with full type annotations.
- Comments and documentation in English.
- No secrets, tokens or private data in the repository.
- Keep stdout free of logs; the stdio transport owns it.
- Update `docs/tools.md` when a tool schema or error code changes.

## Commits

Use a short imperative subject. One logical change per commit is preferred.
