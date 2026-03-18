import os
from datetime import datetime
from skyfield.api import load, Topos
from skyfield.eclipticlib import ecliptic_frame
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("AstroServer")

# Configuration
DATA_DIR = "/home/will/custom_mcp_server/astro_data"
EPH_FILE = "de421.bsp"
EPH_PATH = os.path.join(DATA_DIR, EPH_FILE)

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Load ephemeris (downloads if missing)
load = load.Loader(DATA_DIR)
eph = load(EPH_FILE)
ts = load.timescale()

PLANET_MAP = {
    "sun": eph['sun'],
    "moon": eph['moon'],
    "mercury": eph['mercury'],
    "venus": eph['venus'],
    "mars": eph['mars'],
    "earth": eph['earth'],
    "jupiter": eph['jupiter barycenter'],
    "saturn": eph['saturn barycenter'],
    "uranus": eph['uranus barycenter'],
    "neptune": eph['neptune barycenter'],
    "pluto": eph['pluto barycenter']
}

@mcp.tool()
def get_ecliptic_longitude(planet: str) -> dict:
    """
    Returns the geocentric ecliptic longitude of a planet for the current time.
    Supported planets: sun, moon, mercury, venus, mars, jupiter, saturn, uranus, neptune, pluto.
    """
    p_name = planet.lower().strip()
    if p_name not in PLANET_MAP:
        return {"error": f"Planet '{planet}' not supported. Use one of: {list(PLANET_MAP.keys())}"}

    # Current time
    now = ts.now()
    
    # Earth and the target planet
    earth = eph['earth']
    target = PLANET_MAP[p_name]
    
    # Observe target from Earth
    astrometric = earth.at(now).observe(target)
    
    # Transform to ecliptic coordinates
    lat, lon, distance = astrometric.frame_latlon(ecliptic_frame)
    
    return {
        "planet": p_name,
        "longitude_degrees": lon.degrees,
        "latitude_degrees": lat.degrees,
        "distance_au": distance.au,
        "timestamp_utc": now.utc_iso()
    }

@mcp.tool()
def get_all_planet_longitudes() -> list:
    """Returns the ecliptic longitudes for all supported planets."""
    results = []
    for planet in PLANET_MAP.keys():
        if planet == "earth": continue # Geocentric, so Earth is reference
        results.append(get_ecliptic_longitude(planet))
    return results

if __name__ == "__main__":
    mcp.run(transport="stdio")
