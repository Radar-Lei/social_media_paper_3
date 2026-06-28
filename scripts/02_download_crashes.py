"""
Download police-reported crash data from city open data portals.
Focus on DST-relevant months (Feb-Apr, Oct-Dec) for 2012-2025.
"""

import os
import requests
import pandas as pd
from pathlib import Path
from io import StringIO

OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/crashes")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def download_nyc():
    """NYC Motor Vehicle Collisions via Socrata API."""
    print("Downloading NYC crashes...")
    out_file = OUTPUT_DIR / "nyc_crashes.csv"
    if out_file.exists() and out_file.stat().st_size > 1_000_000:
        print("  Already exists, skipping")
        return

    # Socrata API with SoQL - download all crashes 2012-2025
    # Fields: crash_date, crash_time, borough, number_of_persons_injured, number_of_persons_killed,
    #         number_of_pedestrians_injured, number_of_cyclist_injured
    base_url = "https://data.cityofnewyork.us/resource/h9gi-nx95.csv"

    all_dfs = []
    offset = 0
    limit = 50000

    while True:
        params = {
            "$where": "crash_date >= '2012-01-01T00:00:00' AND crash_date < '2026-01-01T00:00:00'",
            "$limit": limit,
            "$offset": offset,
            "$order": "crash_date ASC",
            "$select": "crash_date,crash_time,borough,zip_code,latitude,longitude,"
                       "number_of_persons_injured,number_of_persons_killed,"
                       "number_of_pedestrians_injured,number_of_pedestrians_killed,"
                       "number_of_cyclist_injured,number_of_cyclist_killed,"
                       "number_of_motorist_injured,number_of_motorist_killed,"
                       "contributing_factor_vehicle_1"
        }

        try:
            resp = requests.get(base_url, params=params, timeout=120)
            resp.raise_for_status()
            chunk = pd.read_csv(StringIO(resp.text))

            if len(chunk) == 0:
                break

            all_dfs.append(chunk)
            offset += limit
            print(f"  Downloaded {offset} rows...")

            if len(chunk) < limit:
                break

        except Exception as e:
            print(f"  Error at offset {offset}: {e}")
            break

    if all_dfs:
        df = pd.concat(all_dfs, ignore_index=True)
        df.to_csv(out_file, index=False)
        print(f"  NYC: {len(df)} crashes saved")
    else:
        print("  NYC: No data downloaded")

def download_chicago():
    """Chicago Traffic Crashes via Socrata API."""
    print("Downloading Chicago crashes...")
    out_file = OUTPUT_DIR / "chicago_crashes.csv"
    if out_file.exists() and out_file.stat().st_size > 1_000_000:
        print("  Already exists, skipping")
        return

    base_url = "https://data.cityofchicago.org/resource/85ca-t3if.csv"
    all_dfs = []
    offset = 0
    limit = 50000

    while True:
        params = {
            "$where": "crash_date >= '2012-01-01T00:00:00' AND crash_date < '2026-01-01T00:00:00'",
            "$limit": limit,
            "$offset": offset,
            "$order": "crash_date ASC",
            "$select": "crash_date,posted_speed_limit,weather_condition,lighting_condition,"
                       "first_crash_type,injuries_total,injuries_fatal,"
                       "injuries_incapacitating,crash_hour,crash_day_of_week,"
                       "latitude,longitude"
        }

        try:
            resp = requests.get(base_url, params=params, timeout=120)
            resp.raise_for_status()
            chunk = pd.read_csv(StringIO(resp.text))

            if len(chunk) == 0:
                break

            all_dfs.append(chunk)
            offset += limit
            print(f"  Downloaded {offset} rows...")

            if len(chunk) < limit:
                break

        except Exception as e:
            print(f"  Error at offset {offset}: {e}")
            break

    if all_dfs:
        df = pd.concat(all_dfs, ignore_index=True)
        df.to_csv(out_file, index=False)
        print(f"  Chicago: {len(df)} crashes saved")

def download_denver():
    """Denver Traffic Accidents via Socrata API."""
    print("Downloading Denver crashes...")
    out_file = OUTPUT_DIR / "denver_crashes.csv"
    if out_file.exists() and out_file.stat().st_size > 100_000:
        print("  Already exists, skipping")
        return

    base_url = "https://data.denvergov.org/resource/v8hd-vfwi.csv"
    all_dfs = []
    offset = 0
    limit = 50000

    while True:
        params = {
            "$limit": limit,
            "$offset": offset,
            "$order": "reported_date ASC",
        }

        try:
            resp = requests.get(base_url, params=params, timeout=120)
            resp.raise_for_status()
            chunk = pd.read_csv(StringIO(resp.text))

            if len(chunk) == 0:
                break

            all_dfs.append(chunk)
            offset += limit
            print(f"  Downloaded {offset} rows...")

            if len(chunk) < limit:
                break

        except Exception as e:
            print(f"  Error at offset {offset}: {e}")
            break

    if all_dfs:
        df = pd.concat(all_dfs, ignore_index=True)
        df.to_csv(out_file, index=False)
        print(f"  Denver: {len(df)} crashes saved")

def download_seattle():
    """Seattle SDOT Collisions via Socrata API."""
    print("Downloading Seattle crashes...")
    out_file = OUTPUT_DIR / "seattle_crashes.csv"
    if out_file.exists() and out_file.stat().st_size > 100_000:
        print("  Already exists, skipping")
        return

    base_url = "https://data.seattle.gov/resource/v7k9-7dn4.csv"
    all_dfs = []
    offset = 0
    limit = 50000

    while True:
        params = {
            "$limit": limit,
            "$offset": offset,
            "$order": "incdate ASC",
        }

        try:
            resp = requests.get(base_url, params=params, timeout=120)
            resp.raise_for_status()
            chunk = pd.read_csv(StringIO(resp.text))

            if len(chunk) == 0:
                break

            all_dfs.append(chunk)
            offset += limit
            print(f"  Downloaded {offset} rows...")

            if len(chunk) < limit:
                break

        except Exception as e:
            print(f"  Error at offset {offset}: {e}")
            break

    if all_dfs:
        df = pd.concat(all_dfs, ignore_index=True)
        df.to_csv(out_file, index=False)
        print(f"  Seattle: {len(df)} crashes saved")

def download_boston():
    """Boston Vision Zero Crash Records."""
    print("Downloading Boston crashes...")
    out_file = OUTPUT_DIR / "boston_crashes.csv"
    if out_file.exists() and out_file.stat().st_size > 100_000:
        print("  Already exists, skipping")
        return

    # Boston uses Analyze Boston portal
    base_url = "https://data.boston.gov/api/3/action/datastore_search"
    resource_id = "12cb3883-56f5-47de-afa5-3b1cf61b257b"

    all_records = []
    offset = 0
    limit = 32000

    while True:
        params = {
            "resource_id": resource_id,
            "limit": limit,
            "offset": offset,
        }

        try:
            resp = requests.get(base_url, params=params, timeout=120)
            resp.raise_for_status()
            result = resp.json().get("result", {})
            records = result.get("records", [])

            if not records:
                break

            all_records.extend(records)
            offset += limit
            print(f"  Downloaded {offset} records...")

            if len(records) < limit:
                break

        except Exception as e:
            print(f"  Error at offset {offset}: {e}")
            break

    if all_records:
        df = pd.DataFrame(all_records)
        df.to_csv(out_file, index=False)
        print(f"  Boston: {len(df)} crashes saved")

def main():
    print("=== City Crash Data Download ===")
    print(f"Output: {OUTPUT_DIR}\n")

    download_nyc()
    download_chicago()
    download_denver()
    download_seattle()
    download_boston()

    print("\n=== Done ===")
    # List files
    for f in sorted(OUTPUT_DIR.glob("*.csv")):
        size_mb = f.stat().st_size / 1_000_000
        print(f"  {f.name}: {size_mb:.1f} MB")

if __name__ == "__main__":
    main()
