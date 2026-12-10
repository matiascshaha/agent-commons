# web

Read web pages as text, through the official MCP fetch server.

## What it gives an agent

- MCP server `fetch`: `mcp-server-fetch`, pinned to an exact version in `mcp.json`.

## When to install it

Opt-in, for agents that need to read pages on the web. The server runs inside the agent's own
container with `uvx`, so that image needs `uv`.
