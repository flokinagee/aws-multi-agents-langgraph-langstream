from mcp.server.fastmcp import FastMCP
from pathlib import Path
import os

mcp = FastMCP("local-tools")

@mcp.tool()
def read_file(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return f"File not found: {path}"
    return p.read_text(encoding="utf-8")

@mcp.tool()
def list_dir(path: str = ".") -> str:
    p = Path(path)
    if not p.exists():
        return f"Path not found: {path}"
    return "\n".join(sorted([x.name + ("/" if x.is_dir() else "") for x in p.iterdir()]))

@mcp.tool()
def env_var(name: str) -> str:
    return os.getenv(name, "")

if __name__ == "__main__":
    mcp.run()