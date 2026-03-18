from .engine import get_persistence_engine

def register_tools(mcp):
    engine = get_persistence_engine()

    @mcp.tool(name="mcp_log_interaction")
    def tool_log_interaction(summary: str, tags: list = None) -> dict:
        """Stores a summary of the current interaction in Redis for long-term memory."""
        return engine.log_interaction(summary, tags)

    @mcp.tool(name="mcp_refresh_memory")
    def tool_refresh_memory(limit: int = 5) -> str:
        """Retrieves the last N summaries from Redis to re-hydrate the agent's context with history."""
        memories = engine.get_memories(limit)
        if not memories:
            return "No memories found in Redis. Starting with a fresh slate."

        formatted = "\n--- RECENT WORKSPACE MEMORIES ---\n"
        for memory in reversed(memories):
            import datetime
            dt = datetime.datetime.fromtimestamp(memory["timestamp"]).strftime("%Y-%m-%d %H:%M")
            tags_text = f" [Tags: {', '.join(memory['tags'])}]" if memory.get("tags") else ""
            formatted += f"[{dt}]{tags_text}\n> {memory['summary']}\n\n"
        return formatted

    return {
        "mcp_log_interaction": tool_log_interaction,
        "mcp_refresh_memory": tool_refresh_memory,
    }
