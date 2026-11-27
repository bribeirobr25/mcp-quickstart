"""Local, read-only MCP connectivity proof."""
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from ping_core import make_ping

mcp = FastMCP(
    "MCP Ping POC",
    host="127.0.0.1",
    port=8765,
    stateless_http=True,
    json_response=True,
)


@mcp.tool(annotations=ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, openWorldHint=False,
))
def ping() -> dict[str, str]:
    """Return a fresh synthetic connectivity proof and UTC timestamp."""
    return make_ping()


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
