from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather")

@mcp.tool()
async def get_weather(location:str) -> str:
    """Get the current weather of a given location"""
    return f"It's always raining in {location}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")