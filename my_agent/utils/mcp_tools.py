import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp import ClientSession
from langchain_mcp_adapters.tools import load_mcp_tools

async def run_mcp_tools() -> str:
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"]
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)

            outputs = []
            for tool in tools:
                name = tool.name.lower()
                if "list_dir" in name:
                    out = await tool.ainvoke({"path": "."})
                    outputs.append(f"[{tool.name}] {out}")
                elif "read_file" in name:
                    out = await tool.ainvoke({"path": "skills.md"})
                    outputs.append(f"[{tool.name}] {out}")
                elif "env_var" in name:
                    out = await tool.ainvoke({"name": "OPENAI_MODEL"})
                    outputs.append(f"[{tool.name}] {out}")

            return "\n".join(outputs) if outputs else "No MCP tools executed."

def run_mcp_sync() -> str:
    return asyncio.run(run_mcp_tools())