"""
Build the city-day analysis panel for DST RDD analysis.

Merges:
1. Reddit daily commute post counts (per city sub)
2. Daily crash counts (per city)
3. Weather controls
4. DST event indicators + running variable

Output: data/analysis/dst_rdd_panel.csv
"""

import os
import json
import re
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import calendar
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
REDDIT_DIR = BASE_DIR / "data" / "reddit_pushshift"
CRASH_DIR = BASE_DIR / "data" / "crashes"
WEATHER_DIR = BASE_DIR / "data" / "weather"
OUTPUT_DIR = BASE_DIR / "data" / "analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Commute keywords (will be refined via split-sample)
COMMUTE_KEYWORDS = re.compile(
    r'\b(commut[ei]|traffic|delay|late\s+to\s+work|subway|bus\b|train\b|'
    r'carpool|rush\s*hour|driving|accident|crash|congestion|metro\b|'
    r'rail\b|highway|freeway|toll\b|parking|gridlock|construction|detour|'
    r'CTA|MBTA|BART|Muni|MTA|SEPTA|MARTA|TriMet|Link\s+light|'
    r'L\s+train|el\s+train|commuter|transit|pedestrian|cyclist|bicycle|'
    r'road\s+closure|lane\s+closure|signal|intersection)\b',
    re.IGNORECASE
)

SAFETY_KEYWORDS = re.compile(
    r'\b(unsafe|danger|scary|crime|mugged|stabbed|attacked|assault|'
    r'robbery|shooting|violent|homeless|harass|threat|fear)\b',
    re.IGNORECASE
)

CITY_SUB_MAP = {
    "nyc": "nyc",
    "chicago": "chicago",
    "losangeles": "losangeles",
    "seattle": "seattle",
    "boston": "boston",
    "portland": "portland",
    "sanfrancisco": "sanfrancisco",
    "washingtondc": "washingtondc",
    "philadelphia": "philadelphia",
    "atlanta": "atlanta",
    "denver": "denver",
    "Minneapolis": "minneapolis",
}

def get_dst_dates():
    """Generate all DST transition dates 2012-2025."""
    events = []
    for year in range(2012, 2026):
        # Spring forward: 2nd Sunday of March
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [week[6] for week in march_cal if week[6] != 0]
        spring = datetime(year, 3, sundays[1])

        # Fall back: 1st Sunday of November
        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [week[6] for week in nov_cal if week[6] != 0]
        fall = datetime(year, 11, sundays[0])

        events.append({"date": spring, "type": "spring_forward", "year": year})
        events.append({"date": fall, "type": "fall_back", "year": year})

    return pd.DataFrame(events)

def parse_reddit_data():
    """Parse Reddit JSON files into daily post counts per city."""
    print("Parsing Reddit data...")
    records = []

    for sub_dir in sorted(REDDIT_DIR.iterdir()):
        if not sub_dir.is_dir():
            continue
        sub_name = sub_dir.name
        city = CITY_SUB_MAP.get(sub_name)
        if not city:
            # Transport subs - assign to "all_cities" for pooled analysis
            city = sub_name

        for json_file in sorted(sub_dir.glob("*.json")):
            try:
                with open(json_file) as f:
                    posts = json.load(f)
            except (json.JSONDecodeError, Exception):
                continue

            if not isinstance(posts, list):
                continue

            for post in posts:
                created = post.get("created_utc")
                if created is None:
                    continue

                # Handle both epoch and ISO format
                if isinstance(created, (int, float)):
                    dt = datetime.utcfromtimestamp(created)
                elif isinstance(created, str):
                    try:
                        dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
                    except:
                        continue
                else:
                    continue

                date_str = dt.strftime("%Y-%m-%d")
                title = post.get("title", "")
                selftext = post.get("selftext", "")
                text = f"{title} {selftext}"

                is_commute = bool(COMMUTE_KEYWORDS.search(text))
                is_safety = bool(SAFETY_KEYWORDS.search(text))

                records.append({
                    "date": date_str,
                    "city": city,
                    "subreddit": sub_name,
                    "is_commute": is_commute,
                    "is_safety": is_safety,
                })

    df = pd.DataFrame(records)
    if len(df) == 0:
        print("  WARNING: No Reddit posts parsed!")
        return pd.DataFrame()

    # Aggregate to city-day level
    daily = df.groupby(["date", "city"]).agg(
        total_posts=("is_commute", "count"),
        commute_posts=("is_commute", "sum"),
        safety_posts=("is_safety", "sum"),
    ).reset_index()

    daily["date"] = pd.to_datetime(daily["date"])
    daily["commute_pct"] = daily["commute_posts"] / daily["total_posts"].clip(lower=1) * 100

    print(f"  Parsed {len(records)} posts → {len(daily)} city-day observations")
    print(f"  Cities: {daily['city'].nunique()}")
    print(f"  Date range: {daily['date'].min()} to {daily['date'].max()}")
    print(f"  Avg commute posts/day (pooled): {daily.groupby('date')['commute_posts'].sum().mean():.1f}")

    return daily

def parse_crash_data():
    """Parse and harmonize crash data from different cities."""
    print("\nParsing crash data...")
    all_crashes = []

    # NYC
    nyc_file = CRASH_DIR / "nyc_crashes.csv"
    if nyc_file.exists():
        df = pd.read_csv(nyc_file, low_memory=False)
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce")
        # Extract hour from crash_time (HH:MM format)
        df["hour"] = pd.to_numeric(df["crash_time"].str.split(":").str[0], errors="coerce")
        df["city"] = "nyc"
        df["injuries"] = pd.to_numeric(df.get("number_of_persons_injured", 0), errors="coerce").fillna(0)
        df["fatalities"] = pd.to_numeric(df.get("number_of_persons_killed", 0), errors="coerce").fillna(0)
        df["ped_cyclist"] = (
            pd.to_numeric(df.get("number_of_pedestrians_injured", 0), errors="coerce").fillna(0) +
            pd.to_numeric(df.get("number_of_cyclist_injured", 0), errors="coerce").fillna(0)
        )
        all_crashes.append(df[["date", "hour", "city", "injuries", "fatalities", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  NYC: {len(df)} crashes")

    # Chicago
    chi_file = CRASH_DIR / "chicago_crashes.csv"
    if chi_file.exists():
        df = pd.read_csv(chi_file, low_memory=False)
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce")
        df["hour"] = pd.to_numeric(df.get("crash_hour"), errors="coerce")
        df["city"] = "chicago"
        df["injuries"] = pd.to_numeric(df.get("injuries_total", 0), errors="coerce").fillna(0)
        df["fatalities"] = pd.to_numeric(df.get("injuries_fatal", 0), errors="coerce").fillna(0)
        df["ped_cyclist"] = 0  # Need to filter by crash type
        all_crashes.append(df[["date", "hour", "city", "injuries", "fatalities", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  Chicago: {len(df)} crashes")

    # Denver
    den_file = CRASH_DIR / "denver_crashes.csv"
    if den_file.exists():
        df = pd.read_csv(den_file, low_memory=False)
        date_col = "reported_date" if "reported_date" in df.columns else df.columns[0]
        df["date"] = pd.to_datetime(df[date_col], errors="coerce")
        df["hour"] = df["date"].dt.hour if df["date"].notna().any() else 0
        df["city"] = "denver"
        df["injuries"] = 0
        df["fatalities"] = 0
        df["ped_cyclist"] = 0
        all_crashes.append(df[["date", "hour", "city", "injuries", "fatalities", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  Denver: {len(df)} crashes")

    # Seattle
    sea_file = CRASH_DIR / "seattle_crashes.csv"
    if sea_file.exists():
        df = pd.read_csv(sea_file, low_memory=False)
        date_col = "incdate" if "incdate" in df.columns else df.columns[0]
        df["date"] = pd.to_datetime(df[date_col], errors="coerce")
        df["hour"] = df["date"].dt.hour if df["date"].notna().any() else 0
        df["city"] = "seattle"
        df["injuries"] = pd.to_numeric(df.get("injuries", 0), errors="coerce").fillna(0)
        df["fatalities"] = pd.to_numeric(df.get("fatalities", 0), errors="coerce").fillna(0)
        df["ped_cyclist"] = (
            pd.to_numeric(df.get("pedcount", 0), errors="coerce").fillna(0) +
            pd.to_numeric(df.get("pedcylcount", 0), errors="coerce").fillna(0)
        )
        all_crashes.append(df[["date", "hour", "city", "injuries", "fatalities", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  Seattle: {len(df)} crashes")

    # Boston
    bos_file = CRASH_DIR / "boston_crashes.csv"
    if bos_file.exists():
        df = pd.read_csv(bos_file, low_memory=False)
        date_col = next((c for c in df.columns if "date" in c.lower() or "dispatch" in c.lower()), df.columns[0])
        df["date"] = pd.to_datetime(df[date_col], errors="coerce")
        df["hour"] = df["date"].dt.hour if df["date"].notna().any() else 0
        df["city"] = "boston"
        df["injuries"] = 0
        df["fatalities"] = 0
        df["ped_cyclist"] = 0
        all_crashes.append(df[["date", "hour", "city", "injuries", "fatalities", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  Boston: {len(df)} crashes")

    if not all_crashes:
        print("  WARNING: No crash data loaded!")
        return pd.DataFrame()

    crashes = pd.concat(all_crashes, ignore_index=True)
    crashes["date"] = crashes["date"].dt.normalize()

    # Aggregate to city-day level
    daily_total = crashes.groupby(["date", "city"]).agg(
        total_crashes=("injuries", "count"),
        total_injuries=("injuries", "sum"),
        total_fatalities=("fatalities", "sum"),
        ped_cyclist_involved=("ped_cyclist", lambda x: (x > 0).sum()),
    ).reset_index()

    # AM crashes (6-10)
    am_crashes = crashes[(crashes["hour"] >= 6) & (crashes["hour"] < 10)]
    daily_am = am_crashes.groupby(["date", "city"]).agg(
        am_crashes=("injuries", "count"),
    ).reset_index()

    daily = daily_total.merge(daily_am, on=["date", "city"], how="left")
    daily["am_crashes"] = daily["am_crashes"].fillna(0).astype(int)

    print(f"\n  Total crash records: {len(crashes)}")
    print(f"  City-day observations: {len(daily)}")
    print(f"  Cities: {daily['city'].unique().tolist()}")

    return daily

def parse_weather_data():
    """Parse weather data for all cities."""
    print("\nParsing weather data...")
    all_weather = []

    for f in sorted(WEATHER_DIR.glob("*_weather.csv")):
        df = pd.read_csv(f)
        df["date"] = pd.to_datetime(df["date"])
        all_weather.append(df)

    if not all_weather:
        print("  WARNING: No weather data found!")
        return pd.DataFrame()

    weather = pd.concat(all_weather, ignore_index=True)
    print(f"  {len(weather)} city-day weather observations")
    return weather

def build_panel():
    """Build the final analysis panel."""
    # Get DST dates
    dst_events = get_dst_dates()
    print(f"\nDST events: {len(dst_events)} (2012-2025)")
    print(dst_events.head())

    # Parse all data sources
    reddit = parse_reddit_data()
    crashes = parse_crash_data()
    weather = parse_weather_data()

    if reddit.empty and crashes.empty:
        print("\n*** FATAL: No data available. Check downloads. ***")
        return

    # Create city-day skeleton around DST events (±21 days)
    panels = []
    for _, event in dst_events.iterrows():
        dst_date = event["date"]
        dst_type = event["type"]
        dst_year = event["year"]

        for city in ["nyc", "chicago", "losangeles", "seattle", "boston",
                      "denver", "portland", "sanfrancisco", "washingtondc",
                      "philadelphia", "atlanta", "minneapolis"]:
            for delta in range(-21, 22):
                d = dst_date + timedelta(days=delta)
                panels.append({
                    "date": d,
                    "city": city,
                    "dst_type": dst_type,
                    "dst_year": dst_year,
                    "dst_date": dst_date,
                    "days_from_dst": delta,
                    "post_dst": 1 if delta >= 0 else 0,
                    "dow": d.weekday(),
                })

    panel = pd.DataFrame(panels)
    panel["date"] = pd.to_datetime(panel["date"])

    # Merge Reddit
    if not reddit.empty:
        panel = panel.merge(
            reddit[["date", "city", "total_posts", "commute_posts", "safety_posts", "commute_pct"]],
            on=["date", "city"],
            how="left"
        )
        for col in ["total_posts", "commute_posts", "safety_posts", "commute_pct"]:
            panel[col] = panel[col].fillna(0)
    else:
        for col in ["total_posts", "commute_posts", "safety_posts", "commute_pct"]:
            panel[col] = 0

    # Merge Crashes
    if not crashes.empty:
        panel = panel.merge(
            crashes[["date", "city", "total_crashes", "am_crashes", "total_injuries", "ped_cyclist_involved"]],
            on=["date", "city"],
            how="left"
        )
        for col in ["total_crashes", "am_crashes", "total_injuries", "ped_cyclist_involved"]:
            panel[col] = panel[col].fillna(0).astype(int)
    else:
        for col in ["total_crashes", "am_crashes", "total_injuries", "ped_cyclist_involved"]:
            panel[col] = 0

    # Merge Weather
    if not weather.empty:
        panel = panel.merge(
            weather[["date", "city", "tmax", "tmin", "precip", "wind_max"]],
            on=["date", "city"],
            how="left"
        )

    # Add convenience variables
    panel["city_year"] = panel["city"] + "_" + panel["dst_year"].astype(str)
    panel["event_id"] = panel["city"] + "_" + panel["dst_type"] + "_" + panel["dst_year"].astype(str)
    panel["is_weekend"] = panel["dow"].isin([5, 6]).astype(int)

    # Normalize commute posts per 1000 total
    panel["commute_per_1k"] = panel["commute_posts"] / panel["total_posts"].clip(lower=1) * 1000

    # Save
    out_file = OUTPUT_DIR / "dst_rdd_panel.csv"
    panel.to_csv(out_file, index=False)

    print(f"\n=== Panel Built ===")
    print(f"Shape: {panel.shape}")
    print(f"Cities: {panel['city'].nunique()}")
    print(f"DST events: {panel['event_id'].nunique()}")
    print(f"Date range: {panel['date'].min()} to {panel['date'].max()}")
    print(f"\n--- Go/No-Go Check ---")
    pooled_daily = panel.groupby("date")["commute_posts"].sum()
    print(f"Avg pooled commute posts/day: {pooled_daily.mean():.1f}")
    print(f"Median pooled commute posts/day: {pooled_daily.median():.1f}")
    print(f"Min/Max: {pooled_daily.min():.0f} / {pooled_daily.max():.0f}")

    if pooled_daily.mean() >= 5:
        print("✅ GO: Sufficient Reddit volume for analysis")
    else:
        print("⚠️ MARGINAL: Reddit volume is low, may need broader keywords or more subs")

    crash_daily = panel.groupby("date")["total_crashes"].sum()
    print(f"\nAvg pooled crashes/day: {crash_daily.mean():.1f}")

    if crash_daily.mean() >= 100:
        print("✅ GO: Sufficient crash data for analysis")
    elif crash_daily.mean() >= 10:
        print("⚠️ MARGINAL: Crash volume OK but not huge")
    else:
        print("❌ NO-GO: Insufficient crash data")

    # Save summary stats
    summary = {
        "panel_shape": list(panel.shape),
        "n_cities": int(panel["city"].nunique()),
        "n_events": int(panel["event_id"].nunique()),
        "avg_commute_posts_per_day": float(pooled_daily.mean()),
        "avg_crashes_per_day": float(crash_daily.mean()),
        "date_range": [str(panel["date"].min()), str(panel["date"].max())],
    }

    with open(OUTPUT_DIR / "panel_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    return panel

if __name__ == "__main__":
    build_panel()
