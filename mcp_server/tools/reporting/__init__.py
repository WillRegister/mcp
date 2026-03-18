from .writer import write_markdown_report


def register_tools(mcp):
    @mcp.tool(name="write_markdown_report")
    def tool_write_markdown_report(
        filename: str,
        content: str,
        directory: str = "/home/will/report",
    ) -> dict:
        """Writes markdown content to a report file and returns the saved path."""
        return write_markdown_report(filename=filename, content=content, directory=directory)

    return {
        "write_markdown_report": tool_write_markdown_report,
    }
