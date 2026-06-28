"""
Download NOAA GHCN-Daily weather data for DST analysis cities.
Uses NOAA Climate Data Online (CDO) web service.
"""

import os
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime
import time

OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/weather")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# GHCN station IDs for downtown weather stations
# These are major airport/downtown stations with complete records
CITY_STATIONS = {
    "nyc": "USW00094728",        # NYC Central Park
    "chicago": "USW00094846",     # Chicago O'Hare
    "losangeles": "USW00023174",  # LA Airport (LAX)
    "seattle": "USW00024233",     # Seattle-Tacoma
    "boston": "USW00014739",      # Boston Logan
    "denver": "USW00023062",      # Denver Stapleton/DIA area
    "portland": "USW00024229",    # Portland Airport
    "sanfrancisco": "USW00023234", # SF Airport
    "washingtondc": "USW00013743", # DC Reagan
    "philadelphia": "USW00013739", # Philadelphia Airport
    "atlanta": "USW00013874",     # Atlanta Hartsfield
    "minneapolis": "USW00014922", # Minneapolis-St Paul
}

def download_ghcn_station(station_id, city, start_year=2012, end_year=2025):
    """Download GHCN-Daily data for a station from NOAA."""
    out_file = OUTPUT_DIR / f"{city}_weather.csv"
    if out_file.exists() and out_file.stat().st_size > 10000:
        print(f"  {city}: already exists, skipping")
        return

    # Use NOAA GHCN-Daily direct FTP/HTTP access
    # Format: https://www1.ncdc.noaa.gov/pub/data/ghcn/daily/by_station/{station}.csv.gz
    # But easier to use the CDO API or direct CSV

    # Alternative: use meteostat or open-meteo API (no token needed)
    print(f"  Downloading {city} ({station_id}) via Open-Meteo...")

    # City coordinates for Open-Meteo
    coords = {
        "nyc": (40.7128, -74.0060),
        "chicago": (41.8781, -87.6298),
        "losangeles": (34.0522, -118.2437),
        "seattle": (47.6062, -122.3321),
        "boston": (42.3601, -71.0589),
        "denver": (39.7392, -104.9903),
        "portland": (45.5152, -122.6784),
        "sanfrancisco": (37.7749, -122.4194),
        "washingtondc": (38.9072, -77.0369),
        "philadelphia": (39.9526, -75.1652),
        "atlanta": (33.7490, -84.3880),
        "minneapolis": (44.9778, -93.2650),
    }

    lat, lon = coords[city]

    # Open-Meteo historical weather API (free, no token)
    all_dfs = []
    for year in range(start_year, end_year + 1):
        url = (f"https://archive-api.open-meteo.com/v1/archive?"
               f"latitude={lat}&longitude={lon}"
               f"&start_date={year}-01-01&end_date={year}-12-31"
               f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
               f"wind_speed_10m_max,sunrise,sunset"
               f"&timezone=America%2FNew_York")

        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            daily = data.get("daily", {})

            if daily and daily.get("time"):
                df = pd.DataFrame({
                    "date": daily["time"],
                    "tmax": daily.get("temperature_2m_max"),
                    "tmin": daily.get("temperature_2m_min"),
                    "precip": daily.get("precipitation_sum"),
                    "wind_max": daily.get("wind_speed_10m_max"),
                    "sunrise": daily.get("sunrise"),
                    "sunset": daily.get("sunset"),
                })
                df["city"] = city
                all_dfs.append(df)

            time.sleep(0.3)
        except Exception as e:
            print(f"    Error {year}: {e}")

    if all_dfs:
        result = pd.concat(all_dfs, ignore_index=True)
        result.to_csv(out_file, index=False)
        print(f"  {city}: {len(result)} days saved")
    else:
        print(f"  {city}: FAILED")

def main():
    print("=== Weather Data Download (Open-Meteo) ===")
    print(f"Output: {OUTPUT_DIR}\n")

    for city in CITY_STATIONS:
        download_ghcn_station(CITY_STATIONS[city], city)

    print("\n=== Done ===")
    for f in sorted(OUTPUT_DIR.glob("*.csv")):
        size_kb = f.stat().st_size / 1000
        print(f"  {f.name}: {size_kb:.0f} KB")

if __name__ == "__main__":
    main()
