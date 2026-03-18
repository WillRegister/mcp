from .astro import (
    get_angular_separation,
    get_elongation,
    get_moon_phase,
    get_planetary_data,
    get_body_longitude,
)

def register_tools(mcp):
    """Register astro tools and return raw call handlers for stdio dispatch."""

    @mcp.tool(name="get_planetary_data")
    def tool_get_planetary_data(planet: str) -> dict:
        """Returns the geocentric ecliptic longitude of a planet."""
        return get_planetary_data(planet)

    @mcp.tool(name="get_sun_longitude")
    def tool_get_sun_longitude() -> dict:
        """Returns the current geocentric ecliptic longitude of the Sun."""
        return get_body_longitude("sun")

    @mcp.tool(name="get_moon_longitude")
    def tool_get_moon_longitude() -> dict:
        """Returns the current geocentric ecliptic longitude of the Moon."""
        return get_body_longitude("moon")

    @mcp.tool(name="get_angular_separation")
    def tool_get_angular_separation(planet1: str, planet2: str) -> dict:
        """Returns the angular separation between two planets in degrees."""
        return get_angular_separation(planet1, planet2)

    @mcp.tool(name="get_moon_phase")
    def tool_get_moon_phase() -> dict:
        """Returns the current moon phase and illumination percentage."""
        return get_moon_phase()

    @mcp.tool(name="get_elongation")
    def tool_get_elongation(planet: str) -> dict:
        """Returns the angular separation between the Sun and a supported body."""
        return get_elongation(planet)

    return {
        "get_planetary_data": tool_get_planetary_data,
        "get_sun_longitude": tool_get_sun_longitude,
        "get_moon_longitude": tool_get_moon_longitude,
        "get_angular_separation": tool_get_angular_separation,
        "get_moon_phase": tool_get_moon_phase,
        "get_elongation": tool_get_elongation,
    }
