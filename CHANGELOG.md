# Changelog

All notable changes to this project are documented in this file.

## [0.1.0]

### Added

- Python MCP server on the official `mcp` v2 SDK and its `MCPServer` API.
- stdio transport by default and optional Streamable HTTP with bearer auth,
  Host/Origin validation, per-client rate limits and request body limits.
- Four read-only tools: `echo`, `get_time`, `read_note` and `http_get`.
- Path containment for notes and SSRF protection for allowlisted HTTP requests.
- Structured tool errors, request timeouts and output limits.
- Protocol, security, ASGI HTTP and shared contract tests, plus a stdio
  subprocess smoke test.
- Docker image, uv lockfile and GitHub Actions quality matrix.
- Configuration, client, deployment and threat-model documentation.
