from .calculator import GematriaCalculator, get_storage_engine

def register_tools(mcp):
    calc = GematriaCalculator()
    storage = get_storage_engine()

    @mcp.tool(name="calculate_gematria")
    def tool_calculate_gematria(text: str) -> dict:
        """Calculates ordinal, reduction, reverse ordinal, reverse reduction, and prime gematria."""
        results = calc.get_all(text)
        try:
            storage.save(results)
        except Exception:
            pass
        return results

    @mcp.tool(name="search_similar_gematria")
    def tool_search_similar_gematria(cipher: str, value: int) -> list:
        """Searches the database for words/phrases with the same gematria value."""
        return storage.search_by_value(cipher, value)

    return {
        "calculate_gematria": tool_calculate_gematria,
        "search_similar_gematria": tool_search_similar_gematria,
    }
