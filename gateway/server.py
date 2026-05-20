from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Gateway")

@mcp.tool()
def health() -> str:
    """Check the health status of the gateway server."""
    return "Gateway Status: Online and Healthy"

if __name__ == "__main__":
    mcp.run()