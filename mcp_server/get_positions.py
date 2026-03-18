from astro import get_planetary_data, PLANET_MAP

for planet in PLANET_MAP.keys():
    if planet == 'earth': continue
    data = get_planetary_data(planet)
    if "error" not in data:
        print(f"{planet}: {data['longitude']:.2f}")
