from pathlib import Path
from runtime import create_server, load_tool_handlers
from stdio_transport import serve_stdio


BASE_DIR = Path(__file__).parent
mcp = create_server()
tool_handlers = load_tool_handlers(mcp, BASE_DIR / "tools")

if __name__ == "__main__":
    serve_stdio(mcp, tool_handlers)
