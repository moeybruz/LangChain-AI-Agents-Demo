import math
import sys

from mcp.server.fastmcp import FastMCP

# Create the MCP Server
mcp = FastMCP("Math")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Adds two numbers together, use for addition operations."""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiplies two numbers together, use for multiplication operations."""
    print(f"[math-server] multiply(a={a}, b={b})", file=sys.stderr)
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> str:
    """Divides two numbers, use for division operations."""
    if b == 0:
        return "Error: Cannot divide by zero."
    print(f"[math-server] divide(a={a}, b={b})", file=sys.stderr)
    return str(a / b)


@mcp.tool()
def square_root(number: float) -> str:
    """Calculates the square root of a number, use for square root operations."""
    if number < 0:
        return "Error: Cannot calculate the square root of a negative number."
    return str(math.sqrt(number))

@mcp.tool()
def area_of_rectangle(width: float, height: float) -> str:
    """Calculates the area of a rectangle given its width and height."""
    if width < 0 or height < 0:
        return "Error: Width and height must be non-negative."
    area = width * height
    return str(area)


# Start the server
if __name__ == "__main__":
    mcp.run(transport="stdio")