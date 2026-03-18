import asyncio
import json
import os
import sys

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport


def build_transport() -> PythonStdioTransport:
    server_python = os.environ.get("MCP_SERVER_PYTHON", sys.executable)
    server_path = os.environ.get("MCP_SERVER_PATH", "/home/will/mcp_server/server.py")
    return PythonStdioTransport(server_path, python_cmd=server_python)


async def run_agent_workflow():
    async with Client(build_transport(), timeout=10, init_timeout=10) as client:
        tools = await client.list_tools()
        print("--- Bridge Active: Found Tools ---")
        for tool in tools:
            print(f" > {tool.name}")

        health = await client.call_tool("get_system_health", {})
        print(f"System Health: {json.dumps(health.model_dump(mode='json'), indent=2)}")

        res = await client.call_tool("calculate_gematria", {"text": "Agentic Freedom"})
        print(f"Gematria Results: {json.dumps(res.model_dump(mode='json'), indent=2)}")


if __name__ == "__main__":
    asyncio.run(run_agent_workflow())
