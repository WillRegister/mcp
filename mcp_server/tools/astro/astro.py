import os
from skyfield.api import load, Loader
from skyfield.framelib import ecliptic_frame



# Configuration
DATA_DIR = "/home/will/data/astro"
EPH_FILE = "de421.bsp"

os.makedirs(DATA_DIR, exist_ok=True)
loader = Loader(DATA_DIR)
eph = loader(EPH_FILE)
ts = loader.timescale()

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

def get_body_longitude(planet: str) -> dict:
    """Returns just the ecliptic longitude for a supported body."""
    data = get_planetary_data(planet)
    if "error" in data:
        return data
    return {
        "planet": data["planet"],
        "longitude": data["longitude"],
        "timestamp": data["timestamp"],
    }

def get_planetary_data(planet: str) -> dict:
    p_name = planet.lower().strip()
    if p_name not in PLANET_MAP:
        return {"error": f"Planet '{planet}' not supported."}

    now = ts.now()
    earth = eph['earth']
    target = PLANET_MAP[p_name]
    
    astrometric = earth.at(now).observe(target)
    lat, lon, distance = astrometric.frame_latlon(ecliptic_frame)
    
    return {
        "planet": p_name,
        "longitude": lon.degrees,
        "latitude": lat.degrees,
        "distance": distance.au,
        "timestamp": now.utc_iso()
    }

def get_elongation(planet: str) -> dict:
    """Returns the angular separation from the Sun for a supported body."""
    p_name = planet.lower().strip()
    if p_name == "sun":
        return {"error": "Elongation from the Sun is not defined for the Sun itself."}
    return get_angular_separation("sun", p_name)

def get_angular_separation(planet1: str, planet2: str) -> dict:
    p1_name = planet1.lower().strip()
    p2_name = planet2.lower().strip()
    
    if p1_name not in PLANET_MAP or p2_name not in PLANET_MAP:
        return {"error": "One or both planets not supported."}
    
    now = ts.now()
    earth = eph['earth']
    
    sep = earth.at(now).observe(PLANET_MAP[p1_name]).separation_from(earth.at(now).observe(PLANET_MAP[p2_name]))
    
    return {
        "p1": p1_name,
        "p2": p2_name,
        "separation": sep.degrees,
        "timestamp": now.utc_iso()
    }

def get_moon_phase() -> dict:
    """Returns the current moon phase and illumination percentage."""
    from skyfield.api import load
    now = ts.now()
    e = eph['earth']
    s = eph['sun']
    m = eph['moon']

    # Phase angle
    p = e.at(now).observe(m).apparent()
    sun = e.at(now).observe(s).apparent()
    _, _, _, _, phase_angle, _ = p.frame_latlon_and_rates(ecliptic_frame)
    # This is a bit complex, let's use a simpler way for illumination
    from skyfield.almanac import fraction_illuminated
    illumination = fraction_illuminated(eph, 'moon', now)
    
    return {
        "illumination": illumination,
        "timestamp": now.utc_iso()
    }
