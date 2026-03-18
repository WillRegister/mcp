import subprocess

def get_system_health() -> dict:
    """Returns the status of the harbor Docker containers."""
    try:
        # Check running containers
        result = subprocess.check_output(["docker", "ps", "--format", "{{.Names}}: {{.Status}}"], text=True)
        containers = result.strip().split("\n")
        if not containers or (len(containers) == 1 and not containers[0]):
             return {"status": "ok", "containers": [], "message": "No containers currently running."}
        return {"status": "ok", "containers": containers}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def register_tools(mcp):
    @mcp.tool(name="get_system_health")
    def tool_get_system_health() -> dict:
        """Returns the status of the harbor Docker containers."""
        return get_system_health()

    return {
        "get_system_health": tool_get_system_health,
    }
