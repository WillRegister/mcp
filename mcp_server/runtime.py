import importlib
import os
import sys
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP


DEBUG_STDIO = os.getenv("MCP_DEBUG_STDIO", "").lower() in {"1", "true", "yes", "on"}


def debug(message: str) -> None:
    if DEBUG_STDIO:
        print(f"[mcp-server] {message}", file=sys.stderr, flush=True)


def create_server() -> FastMCP:
    return FastMCP("MCP-Hub")


def discover_tool_modules(tools_dir: Path) -> list[str]:
    modules: list[str] = []
    for item in sorted(tools_dir.iterdir()):
        if item.is_dir() and (item / "__init__.py").exists():
            modules.append(item.name)
    return modules


def load_tool_handlers(mcp: FastMCP, tools_dir: Path) -> dict[str, Any]:
    handlers: dict[str, Any] = {}

    sys.path.insert(0, str(tools_dir))
    debug(f"discovering tool modules in {tools_dir}")

    for module_name in discover_tool_modules(tools_dir):
        try:
            module = importlib.import_module(module_name)
            register_tools = getattr(module, "register_tools", None)
            if register_tools is None:
                debug(f"skipping {module_name}: no register_tools()")
                continue

            module_handlers = register_tools(mcp) or {}
            handlers.update(module_handlers)
            debug(f"loaded {module_name}: {sorted(module_handlers)}")
        except Exception as exc:
            debug(f"failed to load {module_name}: {type(exc).__name__}: {exc}")

    return handlers
