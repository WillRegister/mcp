import json
import sys
from typing import Any

import anyio
from mcp import types

from runtime import debug


def serialize_model(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump(by_alias=True, exclude_none=True)
    if isinstance(value, list):
        return [serialize_model(item) for item in value]
    if isinstance(value, dict):
        return {key: serialize_model(item) for key, item in value.items()}
    return value


def build_initialize_result(mcp) -> dict[str, Any]:
    init_options = mcp._mcp_server.create_initialization_options()
    result = types.InitializeResult(
        protocolVersion=types.LATEST_PROTOCOL_VERSION,
        capabilities=init_options.capabilities,
        serverInfo=types.Implementation(
            name=init_options.server_name,
            version=init_options.server_version,
        ),
        instructions=init_options.instructions,
    )
    return serialize_model(result)


def list_tools_result(mcp) -> dict[str, Any]:
    tools = anyio.run(mcp.list_tools)
    result = types.ListToolsResult(tools=tools)
    return serialize_model(result)


def call_tool_result(tool_handlers: dict[str, Any], name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    if name not in tool_handlers:
        return {
            "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
            "isError": True,
        }

    try:
        result = tool_handlers[name](**(arguments or {}))
    except Exception as exc:
        debug(f"tool {name} failed: {type(exc).__name__}: {exc}")
        return {
            "content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}],
            "isError": True,
        }

    text = json.dumps(result, ensure_ascii=True, indent=2, default=str)
    payload: dict[str, Any] = {
        "content": [{"type": "text", "text": text}],
        "isError": False,
    }
    if isinstance(result, dict):
        payload["structuredContent"] = result
    return payload


def handle_jsonrpc_message(mcp, tool_handlers: dict[str, Any], message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    request_id = message.get("id")
    params = message.get("params") or {}

    debug(f"received method={method!r} id={request_id!r}")

    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": request_id, "result": build_initialize_result(mcp)}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": list_tools_result(mcp)}
    if method == "tools/call":
        result = call_tool_result(tool_handlers, params.get("name", ""), params.get("arguments"))
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    if request_id is None:
        return None

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "error": {
            "code": -32601,
            "message": f"Method not found: {method}",
        },
    }


def serve_stdio(mcp, tool_handlers: dict[str, Any]) -> None:
    debug("starting manual stdio loop")
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        try:
            message = json.loads(line)
        except json.JSONDecodeError as exc:
            debug(f"invalid json: {exc}")
            continue

        response = handle_jsonrpc_message(mcp, tool_handlers, message)
        if response is None:
            continue

        sys.stdout.write(json.dumps(response, ensure_ascii=True) + "\n")
        sys.stdout.flush()
        debug(f"sent response for id={response.get('id')!r}")
