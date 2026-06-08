"""The shared FastMCP instance.

Tool modules import `mcp` from here and register themselves with `@mcp.tool()`.
Keeping the instance in its own module avoids a circular import between
`server` (which runs it) and the tool modules (which decorate it).
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("snitch")
