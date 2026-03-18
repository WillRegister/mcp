import asyncio
import os
import sys

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport


def build_transport() -> PythonStdioTransport:
    server_python = os.environ.get("MCP_SERVER_PYTHON", sys.executable)
    server_path = os.environ.get("MCP_SERVER_PATH", "/home/will/mcp_server/server.py")
    return PythonStdioTransport(server_path, python_cmd=server_python)


async def test_mcp_server():
    async with Client(build_transport(), timeout=10, init_timeout=10) as client:
        tools = await client.list_tools()
        print("\n--- Available Tools ---")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(test_mcp_server())
