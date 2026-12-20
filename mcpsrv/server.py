from mcp.server import MCPServer

mcp = MCPServer("demo")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two arbitrary numbers a and b and return their sum.

    Use this when the user wants to add two given values together.
    For incrementing a single value by a step, use inc instead.
    """
    return a + b

@mcp.tool()
def inc(a: int | float, step: int | float = 1) -> int | float:
    """Increase a single number a by step and return the result.

    step is optional and defaults to 1. Use this for incrementing a value
    ("plus one", "increase by 2.5"). To add two arbitrary numbers, use add.
    """
    return a + step


@mcp.tool()
def dec(a: int | float, step: int | float = 1) -> int | float:
    """Decrease a single number a by step and return the result.

    step is optional and defaults to 1. Use this for decrementing or
    subtracting from a value ("minus one", "reduce by 3").
    """
    return a - step


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """Return a greeting message for the given name."""
    return f"Hello, {name}!"

# Streamable HTTP requests go to the SDK's default MCP endpoint, /mcp.
# Locally, connect to http://localhost:5030/mcp. With VS Code port forwarding,
# use the unique forwarded address shown in your Ports panel, followed by /mcp,
# for example: https://<your-forwarded-address>/mcp.
# The hostname and port identify the server; /mcp is the endpoint path.
# To change the path, host the server as an ASGI app and configure
# streamable_http_path in streamable_http_app(); check the installed SDK version.
if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=5030)