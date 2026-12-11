# Clients

The server speaks the Model Context Protocol over stdio or Streamable HTTP.
Use stdio for a local host and HTTP when the host runs elsewhere.

## Claude Desktop

Edit the MCP configuration file:

- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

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

Restart Claude Desktop after saving. The tools appear in the tools menu.

## Cursor and other JSON-configured hosts

Hosts that use the `mcpServers` format accept the same block. Keep the command
and paths absolute. If the host supports a working directory field, point it at
the repository root.

## VS Code

Add the server to the workspace or user MCP configuration using the stdio
command above. Use the `env` block for `NOTES_DIR`; do not rely on the shell
environment of the editor.

## HTTP clients

Start the server in HTTP mode:

```bash
MCP_TRANSPORT=http \
MCP_HTTP_HOST=127.0.0.1 \
MCP_HTTP_PORT=3000 \
MCP_AUTH_TOKEN='replace-with-at-least-32-characters' \
uv run wild-mcp-starter
```

Use `http://127.0.0.1:3000/mcp` as the MCP endpoint and send
`Authorization: Bearer <token>` on every request. Browser clients also need
`MCP_HTTP_ALLOWED_ORIGINS` set to their exact origin. Clients without an
`Origin` header do not need it.

For a remote deployment, put the server behind a TLS-terminating proxy, set
`MCP_HTTP_ALLOWED_HOSTS` to the public hostname, and keep the bearer token out
of URLs and logs. See [deployment.md](deployment.md).

## MCP Inspector

Run the Inspector from the project directory:

```bash
npx @modelcontextprotocol/inspector
```

Select stdio, then use `.venv/bin/wild-mcp-starter` as the command. The
Inspector is a development tool; do not expose it to a network.
