# Wild Python MCP Starter

<div align="center">

<img src="docs/assets/hero-python-mcp.svg" alt="Wild Python MCP Starter banner" width="900">

<p><strong>MCP server. Python native.</strong></p>

<a href="https://github.com/WildDevs/wild-python-mcp-starter/actions/workflows/ci.yml"><img src="https://github.com/WildDevs/wild-python-mcp-starter/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
<a href="https://discord.wild-devs.net"><img src="https://img.shields.io/badge/Discord-join%20the%20community-5865F2?logo=discord&logoColor=white" alt="Discord"></a>

</div>

A secure, production-minded MCP server template for Python.

It uses the official `mcp` v2 SDK and its `MCPServer` API, and keeps the security
boundaries explicit: stdio by default, optional Streamable HTTP on loopback,
typed tools, bounded output and a small, readable codebase.

## Quick start

Requires Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/WildDevs/wild-python-mcp-starter.git
cd wild-python-mcp-starter
uv sync
uv run wild-mcp-starter
```

The server starts on stdio and waits for an MCP client. Register it in Claude
Desktop, Cursor, VS Code or another MCP host:

```json
{
  "mcpServers": {
    "wild-python-mcp": {
      "command": "/absolute/path/to/wild-python-mcp-starter/.venv/bin/wild-mcp-starter",
      "env": {
        "NOTES_DIR": "/absolute/path/to/notes"
      }
    }
  }
}
```

Use absolute paths for the command and `NOTES_DIR`. The `notes/` directory is a
safe place to start. Restart the host after editing its MCP configuration.

## MCP Inspector

Run the Inspector from the project directory:

```bash
npx @modelcontextprotocol/inspector
```

Select stdio and use `.venv/bin/wild-mcp-starter` as the command. The Inspector
is a development tool; do not expose it to a network.

## HTTP mode

HTTP is for remote clients or a reverse proxy. Keep the bind address on
loopback unless a proxy and a bearer token are in place.

```bash
MCP_TRANSPORT=http \
MCP_HTTP_HOST=127.0.0.1 \
MCP_HTTP_PORT=3000 \
MCP_AUTH_TOKEN='replace-with-at-least-32-characters' \
uv run wild-mcp-starter
```

The MCP endpoint is `POST /mcp`; `GET /healthz` is unauthenticated and returns
only `{ "status": "ok" }`. When `MCP_AUTH_TOKEN` is set, every `/mcp` request
needs `Authorization: Bearer <token>`. Binding to a non-loopback address
without a token is refused at startup.

See [docs/configuration.md](docs/configuration.md) for all variables and
[docs/deployment.md](docs/deployment.md) for Docker and proxy guidance.

## Tools

| Tool | Purpose | Access |
| --- | --- | --- |
| `echo` | Return the supplied text unchanged | none |
| `get_time` | Current time in an IANA time zone | none |
| `read_note` | Read a Markdown note from `NOTES_DIR` | read-only local |
| `http_get` | Fetch an allowlisted HTTPS URL | network, allowlist required |

`http_get` is disabled until `MCP_HTTP_ALLOWLIST` contains exact hostnames.
Only HTTPS is accepted, redirects are re-checked, and private, loopback,
link-local and metadata addresses are blocked.

The full schemas, limits and error codes are in [docs/tools.md](docs/tools.md).

## Security posture

- stdout carries protocol frames only; logs go to stderr.
- stdio is the default; HTTP is opt-in and loopback-first.
- Bearer tokens are compared in constant time and are never logged.
- Host and Origin headers are validated before the MCP handler runs.
- Per-client rate limits, request body limits and request timeouts are built in.
- Notes are resolved with `realpath` containment; traversal and symlink escapes
  are rejected.
- HTTP calls resolve DNS first, reject private address ranges and re-validate
  every redirect.
- Tool failures are structured results with stable codes instead of stack
  traces.
- No shell execution, file writes or arbitrary command tool is included.

The threat model and reporting process are in [SECURITY.md](SECURITY.md) and
[docs/threat-model.md](docs/threat-model.md).

## Configuration

Copy `.env.example` for reference, or set variables in the MCP client
configuration. The default transport is stdio and the default notes directory is
`./notes`.

The server does not load `.env` automatically; export the variables or use your
process manager's environment support.

## Tests and CI

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run pyright
```

The test suite covers protocol behavior, the shared tool contract, path
containment, SSRF rules, HTTP auth and rate limits, and a stdio subprocess
smoke test.

## Wild Starters

Part of the Wild Devs starter series. Each starter is independent, copyable and
owned by the project that uses it.

- [Wild Agentic Starter](https://github.com/WildDevs/wild-agentic-starter) - one ruleset that every coding agent reads.
- [Wild Node Starter](https://github.com/WildDevs/wild-node-starter) - a production-minded Node.js and TypeScript stack.
- [Wild Node MCP Starter](https://github.com/WildDevs/wild-node-mcp-starter) - a secure TypeScript MCP server.
- [Wild Python MCP Starter](https://github.com/WildDevs/wild-python-mcp-starter) - a secure Python MCP server.

## Built by Wild Devs

Questions and feedback are welcome in the
[Discord](https://discord.wild-devs.net) or at
[wild-devs.net](https://wild-devs.net).

The Node implementation lives at
[WildDevs/wild-node-mcp-starter](https://github.com/WildDevs/wild-node-mcp-starter)
and follows the same tool contract.

## License

MIT, see [LICENSE](LICENSE).
