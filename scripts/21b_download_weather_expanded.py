"""
Download Open-Meteo historical weather data for expanded city set.
Adds tempe (non-DST control) plus philadelphia, seattle, boston, denver.
Skips cities that already have a weather file in data/weather/.
"""

import time
import requests
import pandas as pd
from pathlib import Path

OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/weather")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CITIES = {
    "tempe":        {"lat": 33.4255, "lon": -111.9400, "timezone": "America/Phoenix"},
    "philadelphia": {"lat": 39.9526, "lon": -75.1652,  "timezone": "America/New_York"},
    "seattle":      {"lat": 47.6062, "lon": -122.3321, "timezone": "America/Los_Angeles"},
    "boston":       {"lat": 42.3601, "lon": -71.0589,  "timezone": "America/New_York"},
    "denver":       {"lat": 39.7392, "lon": -104.9903, "timezone": "America/Denver"},
}

START_YEAR = 2012
END_YEAR = 2025


def download_city(city, cfg):
    out_file = OUTPUT_DIR / f"{city}_weather.csv"
    if out_file.exists():
        print(f"  {city}: file already exists, skipping")
        return

    lat, lon, tz = cfg["lat"], cfg["lon"], cfg["timezone"]
    print(f"  Downloading {city} (lat={lat}, lon={lon}, tz={tz})...")

    all_dfs = []
    for year in range(START_YEAR, END_YEAR + 1):
        url = (
            f"https://archive-api.open-meteo.com/v1/archive"
            f"?latitude={lat}&longitude={lon}"
            f"&start_date={year}-01-01&end_date={year}-12-31"
            f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,"
            f"wind_speed_10m_max,sunrise,sunset,daylight_duration"
            f"&timezone={tz.replace('/', '%2F')}"
        )
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            daily = data.get("daily", {})

            if daily and daily.get("time"):
                daylight_sec = daily.get("daylight_duration", [None] * len(daily["time"]))
                daylight_hours = [
                    round(s / 3600, 4) if s is not None else None
                    for s in daylight_sec
                ]
                df = pd.DataFrame({
                    "date":          daily["time"],
                    "tmax":          daily.get("temperature_2m_max"),
                    "tmin":          daily.get("temperature_2m_min"),
                    "precip":        daily.get("precipitation_sum"),
                    "wind_max":      daily.get("wind_speed_10m_max"),
                    "sunrise":       daily.get("sunrise"),
                    "sunset":        daily.get("sunset"),
                    "daylight_hours": daylight_hours,
                    "city":          city,
                })
                all_dfs.append(df)
                print(f"    {year}: {len(df)} days")
            else:
                print(f"    {year}: no data returned")

            time.sleep(0.3)

        except Exception as e:
            print(f"    {year}: ERROR — {e}")

    if all_dfs:
        result = pd.concat(all_dfs, ignore_index=True)
        result.to_csv(out_file, index=False)
        print(f"  {city}: {len(result)} days saved -> {out_file.name}")
    else:
        print(f"  {city}: FAILED — no data downloaded")


def main():
    print("=== Weather Download: Expanded Cities (Open-Meteo) ===")
    print(f"Output dir: {OUTPUT_DIR}\n")

    for city, cfg in CITIES.items():
        download_city(city, cfg)

    print("\n=== Summary ===")
    for f in sorted(OUTPUT_DIR.glob("*.csv")):
        size_kb = f.stat().st_size / 1000
        print(f"  {f.name}: {size_kb:.0f} KB")


if __name__ == "__main__":
    main()
