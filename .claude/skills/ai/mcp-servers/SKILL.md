---
name: mcp-servers
description: "Build and test a local MCP server, separating tools, resources and transport from any remote deployment."
category: ai
tags: [mcp, model-context-protocol, agents, tools, server, llm, integration]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-25
updated: 2026-09-28
author: ssrjkk
---
# Model Context Protocol Servers

## When to Use

Use MCP when an application needs a standard way to discover and call tools or read resources. Prefer `stdio` for a trusted local child process. A remote Streamable HTTP deployment is a separate security and operational boundary.

## Quick Start

The demo needs no keys and makes no requests to external services.

```bash
python -m pip install "mcp==1.30.0"
python workshop_mcp.py
```

## Examples

<!-- bounded-ai-smoke -->
```python
import asyncio
import sys
from pathlib import Path
from typing import Literal

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

server = FastMCP("workshop-fixture")


@server.tool()
def workshop_hours(day: Literal["monday", "tuesday"]) -> str:
    """Return opening time from the local workshop fixture."""
    return {"monday": "09:00", "tuesday": "10:00"}[day]


@server.resource("workshop://location")
def workshop_location() -> str:
    return "Room B"


async def verify() -> None:
    params = StdioServerParameters(
        command=sys.executable, args=[str(Path(__file__).resolve()), "serve"]
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as client:
            await client.initialize()
            assert [tool.name for tool in (await client.list_tools()).tools] == ["workshop_hours"]
            result = await client.call_tool("workshop_hours", {"day": "monday"})
            assert not result.isError
            assert result.content[0].model_dump()["text"] == "09:00"
            invalid = await client.call_tool("workshop_hours", {"day": "wednesday"})
            assert invalid.isError
            resources = await client.list_resources()
            assert [str(item.uri) for item in resources.resources] == ["workshop://location"]
            location = await client.read_resource(resources.resources[0].uri)
            assert location.contents[0].model_dump()["text"] == "Room B"
    print("tool, schema and resource OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["serve"]:
        server.run(transport="stdio")
    else:
        asyncio.run(verify())
```

## Step-by-Step

1. Identify the minimal capability. A tool performs an operation; a resource exposes addressable content; a prompt is a reusable template. These are distinct, not interchangeable.
2. Choose transport. On stdio, reserve stdout for protocol messages and use stderr for diagnostics. Do not launch a server from untrusted code.
3. Verify capability discovery and operation with a real client. Ensure invalid inputs report errors, not success payloads.
4. Before a separate remote deployment, review the selected specification revision and apply appropriate transport authorization, Origin validation and least-privilege access. Protect secrets and do not expose raw file paths or database credentials.

## Validation

Save as `workshop_mcp.py`. The command creates a client that starts the server, negotiates the protocol, lists and calls a read-only tool, rejects an invalid enum value and reads a synthetic resource before exiting.

## Limits and Troubleshooting

This is an offline Python SDK 1.x fixture, not a hosted MCP endpoint, security audit or model integration. It does not exercise prompts, HTTP, authentication or authorization. For handshake failures, check executable, SDK version and whether startup output contaminated stdout.

## References

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
