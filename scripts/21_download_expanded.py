"""
Download crash data for 5 additional cities to expand DST study.
KEY: Tempe AZ is a non-DST control (Arizona does not observe DST).

Cities:
  1. Tempe AZ      -- non-DST control, ArcGIS FeatureServer (56k records)
  2. Philadelphia  -- PA Open Data Socrata (filter county_name='Philadelphia')
  3. Seattle       -- ArcGIS FeatureServer via Seattle CityGIS (259k records)
  4. Boston        -- Analyze Boston CKAN datastore (42k records)
  5. Denver        -- ArcGIS FeatureServer 5YR dataset (282k records)

Skip any city whose CSV already exists in data/crashes/.
"""

import sys
import time
import requests
import pandas as pd
from pathlib import Path
from io import StringIO

OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/crashes")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "DST-Crash-Study/1.0 (research)"
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def already_exists(path: Path, min_bytes: int = 50_000) -> bool:
    return path.exists() and path.stat().st_size >= min_bytes


def _get_arcgis_oid_field(service_url: str, layer_id: int) -> str:
    """Return the OID field name for an ArcGIS FeatureServer layer."""
    layer_url = f"{service_url.rstrip('/')}/{layer_id}"
    try:
        resp = requests.get(layer_url, params={"f": "json"}, headers=HEADERS, timeout=30)
        data = resp.json()
        oid_field = data.get("objectIdField")
        if oid_field:
            return oid_field
        # Fall back: find the first OID-type field
        for field in data.get("fields", []):
            if field.get("type") == "esriFieldTypeOID":
                return field["name"]
    except Exception:
        pass
    return "OBJECTID"  # default


def arcgis_download(service_url: str, layer_id: int, label: str,
                    page_size: int = 2000) -> pd.DataFrame | None:
    """
    Download all features from an ArcGIS FeatureServer layer using
    pagination via resultOffset / resultRecordCount.
    Auto-detects the OID field name from layer metadata.
    """
    query_url = f"{service_url.rstrip('/')}/{layer_id}/query"
    oid_field = _get_arcgis_oid_field(service_url, layer_id)
    all_features = []
    offset = 0

    while True:
        params = {
            "where": "1=1",
            "outFields": "*",
            "f": "json",
            "resultOffset": offset,
            "resultRecordCount": page_size,
            "orderByFields": f"{oid_field} ASC",
        }
        try:
            resp = requests.get(query_url, params=params, headers=HEADERS, timeout=180)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            print(f"  [{label}] ArcGIS ERROR at offset {offset}: {e}")
            break

        if "error" in data:
            print(f"  [{label}] ArcGIS API error: {data['error']}")
            break

        features = data.get("features", [])
        if not features:
            break

        rows = [feat["attributes"] for feat in features]
        all_features.extend(rows)
        offset += len(features)

        if offset % 10000 < page_size:
            print(f"  [{label}] fetched {offset:,} records...")

        exceeded = data.get("exceededTransferLimit", False)
        if not exceeded and len(features) < page_size:
            break

        time.sleep(0.15)

    if all_features:
        print(f"  [{label}] total fetched: {len(all_features):,} records")
        return pd.DataFrame(all_features)

    return None


def socrata_download(base_url: str, params_extra: dict, order_field: str,
                     label: str, limit: int = 50_000) -> pd.DataFrame | None:
    """Generic Socrata paginated download."""
    all_dfs = []
    offset = 0

    while True:
        params = {
            "$limit": limit,
            "$offset": offset,
            "$order": f"{order_field} ASC",
            **params_extra,
        }
        try:
            resp = requests.get(base_url, params=params, headers=HEADERS, timeout=180)
            resp.raise_for_status()
            chunk = pd.read_csv(StringIO(resp.text))
        except Exception as e:
            print(f"  [{label}] ERROR at offset {offset}: {e}")
            break

        if len(chunk) == 0:
            break

        all_dfs.append(chunk)
        offset += limit
        if offset % 100_000 < limit:
            print(f"  [{label}] downloaded {offset:,} rows so far...")

        if len(chunk) < limit:
            break

        time.sleep(0.3)

    if all_dfs:
        return pd.concat(all_dfs, ignore_index=True)
    return None


# ---------------------------------------------------------------------------
# 1. Tempe AZ  (NON-DST control)
# ---------------------------------------------------------------------------

def download_tempe():
    label = "Tempe AZ"
    out_file = OUTPUT_DIR / "tempe_crashes.csv"
    print(f"\nDownloading {label} crashes (NON-DST CONTROL)...")

    if already_exists(out_file):
        print(f"  Already exists ({out_file.stat().st_size/1e6:.1f} MB), skipping.")
        return True

    # ArcGIS FeatureServer (confirmed working: 56,707 records)
    service_url = (
        "https://services.arcgis.com/lQySeXwbBg53XWDi/arcgis/rest/services/"
        "CrashDataReportforGISstory/FeatureServer"
    )

    df = arcgis_download(service_url, layer_id=0, label=label)

    if df is not None and len(df) > 0:
        df.to_csv(out_file, index=False)
        print(f"  {label}: {len(df):,} rows saved")
        return True

    print(f"  {label}: FAILED")
    return False


# ---------------------------------------------------------------------------
# 2. Philadelphia (PA Open Data, Socrata)
# ---------------------------------------------------------------------------

def download_philadelphia():
    label = "Philadelphia"
    out_file = OUTPUT_DIR / "philadelphia_crashes.csv"
    print(f"\nDownloading {label} crashes...")

    if already_exists(out_file):
        print(f"  Already exists ({out_file.stat().st_size/1e6:.1f} MB), skipping.")
        return True

    # Note: county_name is text, crash_year is stored as text string (e.g. '2020')
    # Comparison with text works: crash_year>='2012' AND crash_year<='2025'
    base_url = "https://data.pa.gov/resource/dc5b-gebx.csv"
    where_clause = (
        "county_name='Philadelphia' "
        "AND crash_year>='2012' AND crash_year<='2025'"
    )

    df = socrata_download(
        base_url=base_url,
        params_extra={"$where": where_clause},
        order_field="crash_year",
        label=label,
        limit=50_000,
    )

    if df is not None and len(df) > 0:
        df.to_csv(out_file, index=False)
        print(f"  {label}: {len(df):,} rows saved")
        return True

    print(f"  {label}: FAILED")
    return False


# ---------------------------------------------------------------------------
# 3. Seattle (ArcGIS FeatureServer via SeattleCityGIS)
# ---------------------------------------------------------------------------

def download_seattle():
    label = "Seattle"
    out_file = OUTPUT_DIR / "seattle_crashes.csv"
    print(f"\nDownloading {label} crashes...")

    if already_exists(out_file):
        print(f"  Already exists ({out_file.stat().st_size/1e6:.1f} MB), skipping.")
        return True

    # ArcGIS FeatureServer (confirmed working: 259,635 records)
    service_url = (
        "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/"
        "SDOT_Collisions_All_Years/FeatureServer"
    )

    df = arcgis_download(service_url, layer_id=0, label=label)

    if df is not None and len(df) > 0:
        df.to_csv(out_file, index=False)
        print(f"  {label}: {len(df):,} rows saved")
        return True

    print(f"  {label}: FAILED")
    return False


# ---------------------------------------------------------------------------
# 4. Boston (Analyze Boston CKAN datastore)
# ---------------------------------------------------------------------------

def download_boston():
    label = "Boston"
    out_file = OUTPUT_DIR / "boston_crashes.csv"
    print(f"\nDownloading {label} crashes...")

    if already_exists(out_file):
        print(f"  Already exists ({out_file.stat().st_size/1e6:.1f} MB), skipping.")
        return True

    # --- Attempt 1: direct CSV download (URL from CKAN resource metadata) ---
    direct_url = (
        "https://data.boston.gov/dataset/7b29c1b2-7ec2-4023-8292-c24f5d8f0905/"
        "resource/e4bfe397-6bfc-49c5-9367-c879fac7401d/download/tmprrik5cay.csv"
    )
    try:
        print(f"  Trying direct CSV...")
        resp = requests.get(direct_url, headers=HEADERS, timeout=300)
        resp.raise_for_status()
        df = pd.read_csv(StringIO(resp.text))
        if len(df) > 100:
            df.to_csv(out_file, index=False)
            print(f"  {label}: {len(df):,} rows saved via direct CSV")
            return True
        else:
            print(f"  Direct CSV returned only {len(df)} rows — trying CKAN API")
    except Exception as e:
        print(f"  Direct CSV failed: {e}")

    # --- Attempt 2: CKAN datastore_search (confirmed: resource_id correct, 42k records) ---
    ckan_url = "https://data.boston.gov/api/3/action/datastore_search"
    resource_id = "e4bfe397-6bfc-49c5-9367-c879fac7401d"

    all_records = []
    offset = 0
    limit = 32_000

    while True:
        params = {
            "resource_id": resource_id,
            "limit": limit,
            "offset": offset,
        }
        try:
            resp = requests.get(ckan_url, params=params, headers=HEADERS, timeout=180)
            resp.raise_for_status()
            result = resp.json().get("result", {})
            records = result.get("records", [])
        except Exception as e:
            print(f"  [{label}] CKAN ERROR at offset {offset}: {e}")
            break

        if not records:
            break

        all_records.extend(records)
        offset += len(records)
        print(f"  [{label}] CKAN fetched {offset:,} records...")

        if len(records) < limit:
            break

        time.sleep(0.3)

    if all_records:
        df = pd.DataFrame(all_records)
        df.to_csv(out_file, index=False)
        print(f"  {label}: {len(df):,} rows saved via CKAN")
        return True

    print(f"  {label}: FAILED")
    return False


# ---------------------------------------------------------------------------
# 5. Denver (ArcGIS FeatureServer, 5-year rolling dataset)
# ---------------------------------------------------------------------------

def download_denver():
    label = "Denver"
    out_file = OUTPUT_DIR / "denver_crashes.csv"
    print(f"\nDownloading {label} crashes...")

    if already_exists(out_file):
        print(f"  Already exists ({out_file.stat().st_size/1e6:.1f} MB), skipping.")
        return True

    # ArcGIS FeatureServer, layer ID 325 (confirmed working: 282,244 records)
    # Note: dataset is rolling 5-year window — covers approximately 2020-2025
    service_url = (
        "https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/arcgis/rest/services/"
        "ODC_CRIME_TRAFFICACCIDENTS5YR_P/FeatureServer"
    )

    df = arcgis_download(service_url, layer_id=325, label=label)

    if df is not None and len(df) > 0:
        df.to_csv(out_file, index=False)
        print(f"  {label}: {len(df):,} rows saved")
        return True

    print(f"  {label}: FAILED")
    return False


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def print_summary():
    print("\n" + "=" * 65)
    print("CRASH DATA FILE SUMMARY")
    print("=" * 65)

    csv_files = sorted(OUTPUT_DIR.glob("*.csv"))
    if not csv_files:
        print("  No CSV files found.")
        return

    total_rows = 0
    for f in csv_files:
        size_mb = f.stat().st_size / 1_000_000
        try:
            with open(f, "r", encoding="utf-8", errors="replace") as fh:
                nrows = sum(1 for _ in fh) - 1
        except Exception:
            nrows = -1
        total_rows += max(nrows, 0)
        dst_note = " [NON-DST CONTROL]" if "tempe" in f.name else ""
        print(f"  {f.name:<38} {nrows:>10,} rows   {size_mb:>7.1f} MB{dst_note}")

    print(f"\n  TOTAL rows across all files: {total_rows:,}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 65)
    print("EXPANDED CITY CRASH DATA DOWNLOAD")
    print("DST Study — Adding non-DST control (Tempe AZ) + 4 more cities")
    print("=" * 65)

    results = {}

    results["Tempe AZ (NON-DST CONTROL)"] = download_tempe()
    results["Philadelphia"] = download_philadelphia()
    results["Seattle"] = download_seattle()
    results["Boston"] = download_boston()
    results["Denver"] = download_denver()

    print("\n" + "=" * 65)
    print("DOWNLOAD RESULTS")
    print("=" * 65)
    for city, ok in results.items():
        status = "OK" if ok else "FAILED"
        print(f"  {city:<35} {status}")

    print_summary()

    if not results.get("Tempe AZ (NON-DST CONTROL)"):
        print("\nCRITICAL: Tempe AZ (non-DST control) FAILED to download!")
        sys.exit(1)


if __name__ == "__main__":
    main()
