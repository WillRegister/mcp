import argparse
import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client


CONFIG_PATH = Path("/home/will/mcp_client/config.json")
DEFAULT_TIMEOUT_SECONDS = 10.0


def load_config() -> dict[str, Any]:
    return json.loads(CONFIG_PATH.read_text())


def resolve_server(config: dict[str, Any], server_name: str | None) -> tuple[str, dict[str, Any]]:
    selected = server_name or config["default_server"]
    servers = config["servers"]
    if selected not in servers:
        raise SystemExit(f"Unknown server: {selected}")
    return selected, servers[selected]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MCP client for local stdio or HTTP servers")
    subparsers = parser.add_subparsers(dest="command")

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--server", help="Server name from config.json")
    common.add_argument(
        "--timeout-seconds",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="Timeout for initialize and request operations",
    )
    common.add_argument("--json", action="store_true", help="Print JSON output when available")

    subparsers.add_parser("describe-server", parents=[common], help="Print resolved server config")
    subparsers.add_parser("debug-initialize", parents=[common], help="Initialize a session and print server info")
    subparsers.add_parser("list-tools", parents=[common], help="List available tools")

    call_tool = subparsers.add_parser("call-tool", parents=[common], help="Call a tool")
    call_tool.add_argument("tool_name", help="Tool name to call")
    call_tool.add_argument("--args-json", default="{}", help="JSON object of tool arguments")

    return parser


def print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=True))


def print_header(server_name: str, server: dict[str, Any]) -> None:
    print(f"--- MCP Client: {server_name} ({server['transport']}) ---")


@asynccontextmanager
async def open_session(server: dict[str, Any]):
    if server["transport"] == "stdio":
        server_params = StdioServerParameters(
            command=server["command"],
            args=server.get("args", []),
            cwd=server.get("cwd"),
            env=server.get("env"),
        )
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                yield session
        return

    if server["transport"] == "streamable-http":
        async with streamable_http_client(server["url"]) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                yield session
        return

    raise SystemExit(f"Unsupported transport: {server['transport']}")


async def initialize_session(session: ClientSession, timeout_seconds: float):
    return await asyncio.wait_for(session.initialize(), timeout=timeout_seconds)


def format_tool_summary(tool: Any) -> str:
    description = tool.description or ""
    return f"- {tool.name}: {description}"


async def command_describe_server(server_name: str, server: dict[str, Any], as_json: bool) -> None:
    payload = {"name": server_name, "server": server}
    if as_json:
        print_json(payload)
        return

    print(f"name: {server_name}")
    print(f"transport: {server['transport']}")
    if server["transport"] == "stdio":
        print(f"command: {server['command']}")
        print(f"args: {server.get('args', [])}")
        if server.get("cwd"):
            print(f"cwd: {server['cwd']}")
    else:
        print(f"url: {server['url']}")


async def command_debug_initialize(server_name: str, server: dict[str, Any], timeout_seconds: float, as_json: bool) -> None:
    print_header(server_name, server)
    async with open_session(server) as session:
        result = await initialize_session(session, timeout_seconds)
        payload = result.model_dump(by_alias=True, exclude_none=True)
        if as_json:
            print_json(payload)
            return

        print("\n[Initialize Result]")
        print(f"protocolVersion: {payload['protocolVersion']}")
        print(f"serverInfo: {payload['serverInfo']['name']} {payload['serverInfo']['version']}")
        print(f"capabilities: {json.dumps(payload['capabilities'], ensure_ascii=True)}")
        if payload.get("instructions"):
            print(f"instructions: {payload['instructions']}")


async def command_list_tools(server_name: str, server: dict[str, Any], timeout_seconds: float, as_json: bool) -> None:
    print_header(server_name, server)
    async with open_session(server) as session:
        await initialize_session(session, timeout_seconds)
        tools = await asyncio.wait_for(session.list_tools(), timeout=timeout_seconds)
        payload = tools.model_dump(by_alias=True, exclude_none=True)
        if as_json:
            print_json(payload)
            return

        print("\n[Tools]")
        for tool in tools.tools:
            print(format_tool_summary(tool))


async def command_call_tool(
    server_name: str,
    server: dict[str, Any],
    timeout_seconds: float,
    as_json: bool,
    tool_name: str,
    args_json: str,
) -> None:
    arguments = json.loads(args_json)
    print_header(server_name, server)
    async with open_session(server) as session:
        await initialize_session(session, timeout_seconds)
        result = await asyncio.wait_for(session.call_tool(tool_name, arguments), timeout=timeout_seconds)
        payload = result.model_dump(by_alias=True, exclude_none=True)
        if as_json:
            print_json(payload)
            return

        print("\n[Tool Result]")
        print(json.dumps(payload, indent=2, ensure_ascii=True))


async def main() -> None:
    parser = build_parser()
    parsed = parser.parse_args()

    if parsed.command is None:
        parsed = parser.parse_args(["list-tools"])

    config = load_config()
    server_name, server = resolve_server(config, getattr(parsed, "server", None))

    if parsed.command == "describe-server":
        await command_describe_server(server_name, server, parsed.json)
        return
    if parsed.command == "debug-initialize":
        await command_debug_initialize(server_name, server, parsed.timeout_seconds, parsed.json)
        return
    if parsed.command == "list-tools":
        await command_list_tools(server_name, server, parsed.timeout_seconds, parsed.json)
        return
    if parsed.command == "call-tool":
        await command_call_tool(
            server_name,
            server,
            parsed.timeout_seconds,
            parsed.json,
            parsed.tool_name,
            parsed.args_json,
        )
        return

    raise SystemExit(f"Unknown command: {parsed.command}")


if __name__ == "__main__":
    asyncio.run(main())
