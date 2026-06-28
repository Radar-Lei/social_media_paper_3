"""
Full analysis: merge Reddit + crash + weather → panel → RD estimation.
Runs Python panel construction then calls R for rdrobust.
"""

import pandas as pd
import numpy as np
import calendar
import json
from datetime import datetime, timedelta
from pathlib import Path
import subprocess

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
REDDIT_FILE = BASE_DIR / "data" / "reddit_pushshift" / "reddit_daily_counts.csv"
CRASH_DIR = BASE_DIR / "data" / "crashes"
WEATHER_DIR = BASE_DIR / "data" / "weather"
OUTPUT_DIR = BASE_DIR / "data" / "analysis"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

for d in [OUTPUT_DIR, RESULTS_DIR, FIGURES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

CITY_SUBS = ["nyc", "chicago", "losangeles", "seattle", "boston",
             "portland", "sanfrancisco", "washingtondc", "philadelphia",
             "atlanta", "denver", "minneapolis"]


def get_dst_dates():
    events = []
    for year in range(2012, 2026):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [week[6] for week in march_cal if week[6] != 0]
        spring = datetime(year, 3, sundays[1])
        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [week[6] for week in nov_cal if week[6] != 0]
        fall = datetime(year, 11, sundays[0])
        events.append({"date": spring, "type": "spring_forward", "year": year})
        events.append({"date": fall, "type": "fall_back", "year": year})
    return events


def build_reddit_panel():
    """Aggregate Reddit daily counts to pooled city-day level."""
    print("Loading Reddit data...")
    df = pd.read_csv(REDDIT_FILE)
    df["date"] = pd.to_datetime(df["date"])

    # Filter to city subs only (lowercase match)
    city_df = df[df["subreddit"].str.lower().isin([s.lower() for s in CITY_SUBS])].copy()

    # Also include transport subs
    transport_df = df[df["subreddit"].str.lower().isin(["transit", "bikecommuting"])].copy()

    # Combine
    all_df = pd.concat([city_df, transport_df], ignore_index=True)

    # Aggregate to date level (pool all subs)
    daily = all_df.groupby("date").agg(
        reddit_total=("total_posts", "sum"),
        reddit_commute=("commute_posts", "sum"),
        reddit_safety=("safety_posts", "sum"),
        n_subs=("subreddit", "nunique"),
    ).reset_index()

    daily["commute_per_1k"] = daily["reddit_commute"] / daily["reddit_total"].clip(lower=1) * 1000

    print(f"  Reddit pooled daily: {len(daily)} days")
    print(f"  Avg commute posts/day: {daily['reddit_commute'].mean():.1f}")
    return daily


def build_crash_panel():
    """Load and aggregate crash data to pooled city-day."""
    print("Loading crash data...")
    all_dfs = []

    # NYC
    nyc_file = CRASH_DIR / "nyc_crashes.csv"
    if nyc_file.exists():
        df = pd.read_csv(nyc_file, low_memory=False,
                         usecols=["crash_date", "crash_time",
                                  "number_of_persons_injured", "number_of_persons_killed"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
        df["hour"] = pd.to_numeric(df["crash_time"].str.split(":").str[0], errors="coerce")
        df = df.dropna(subset=["date"])

        daily = df.groupby("date").agg(total=("hour", "count")).reset_index()
        am = df[(df["hour"] >= 6) & (df["hour"] < 10)].groupby("date").size().reset_index(name="am_crashes")
        pm = df[(df["hour"] >= 16) & (df["hour"] < 19)].groupby("date").size().reset_index(name="pm_crashes")
        daily = daily.merge(am, on="date", how="left").merge(pm, on="date", how="left")
        daily["city"] = "nyc"
        all_dfs.append(daily)
        print(f"  NYC: {len(daily)} days")

    # Chicago
    chi_file = CRASH_DIR / "chicago_crashes.csv"
    if chi_file.exists():
        df = pd.read_csv(chi_file, low_memory=False,
                         usecols=["crash_date", "crash_hour"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
        df["hour"] = pd.to_numeric(df["crash_hour"], errors="coerce")
        df = df.dropna(subset=["date"])

        daily = df.groupby("date").agg(total=("hour", "count")).reset_index()
        am = df[(df["hour"] >= 6) & (df["hour"] < 10)].groupby("date").size().reset_index(name="am_crashes")
        pm = df[(df["hour"] >= 16) & (df["hour"] < 19)].groupby("date").size().reset_index(name="pm_crashes")
        daily = daily.merge(am, on="date", how="left").merge(pm, on="date", how="left")
        daily["city"] = "chicago"
        all_dfs.append(daily)
        print(f"  Chicago: {len(daily)} days")

    crashes = pd.concat(all_dfs, ignore_index=True)
    crashes["am_crashes"] = crashes["am_crashes"].fillna(0).astype(int)
    crashes["pm_crashes"] = crashes["pm_crashes"].fillna(0).astype(int)

    # Pool across cities
    pooled = crashes.groupby("date").agg(
        crash_total=("total", "sum"),
        crash_am=("am_crashes", "sum"),
        crash_pm=("pm_crashes", "sum"),
        n_crash_cities=("city", "nunique"),
    ).reset_index()

    print(f"  Pooled crash daily: {len(pooled)} days")
    return pooled


def build_weather_panel():
    """Load pooled weather."""
    print("Loading weather data...")
    dfs = []
    for city in ["nyc", "chicago"]:
        f = WEATHER_DIR / f"{city}_weather.csv"
        if f.exists():
            df = pd.read_csv(f)
            df["date"] = pd.to_datetime(df["date"])
            dfs.append(df)

    if not dfs:
        return pd.DataFrame()

    weather = pd.concat(dfs, ignore_index=True)
    # Average across cities
    pooled = weather.groupby("date").agg(
        tmax=("tmax", "mean"),
        tmin=("tmin", "mean"),
        precip=("precip", "mean"),
        wind_max=("wind_max", "mean"),
    ).reset_index()

    print(f"  Pooled weather: {len(pooled)} days")
    return pooled


def build_full_panel():
    """Merge everything into DST analysis panel."""
    reddit = build_reddit_panel()
    crashes = build_crash_panel()
    weather = build_weather_panel()

    dst_events = get_dst_dates()

    # Build skeleton
    records = []
    for event in dst_events:
        dst_date = event["date"]
        for delta in range(-21, 22):
            d = dst_date + timedelta(days=delta)
            records.append({
                "date": pd.Timestamp(d),
                "dst_type": event["type"],
                "dst_year": event["year"],
                "dst_date": pd.Timestamp(dst_date),
                "days_from_dst": delta,
                "post_dst": 1 if delta >= 0 else 0,
                "dow": d.weekday(),
                "is_weekend": 1 if d.weekday() >= 5 else 0,
            })

    panel = pd.DataFrame(records)

    # Merge
    panel = panel.merge(reddit, on="date", how="left")
    panel = panel.merge(crashes, on="date", how="left")
    panel = panel.merge(weather, on="date", how="left")

    # Fill NAs
    for col in ["reddit_total", "reddit_commute", "reddit_safety",
                "crash_total", "crash_am", "crash_pm"]:
        panel[col] = panel[col].fillna(0).astype(int)

    panel["commute_per_1k"] = panel["reddit_commute"] / panel["reddit_total"].clip(lower=1) * 1000

    # Event ID
    panel["event_id"] = panel["dst_type"] + "_" + panel["dst_year"].astype(str)

    # Save
    out_file = OUTPUT_DIR / "full_dst_panel.csv"
    panel.to_csv(out_file, index=False)

    print(f"\n=== Full Panel ===")
    print(f"Shape: {panel.shape}")
    print(f"Events: {panel['event_id'].nunique()}")
    print(f"Date range: {panel['date'].min()} to {panel['date'].max()}")
    print(f"Avg Reddit commute/day: {panel['reddit_commute'].mean():.1f}")
    print(f"Avg crashes/day: {panel['crash_total'].mean():.1f}")

    # Quick summary by type
    for dtype in ["spring_forward", "fall_back"]:
        sub = panel[panel["dst_type"] == dtype]
        wd = sub[sub["is_weekend"] == 0]
        pre = wd[wd["post_dst"] == 0]
        post = wd[(wd["days_from_dst"] >= 1) & (wd["days_from_dst"] <= 5)]
        print(f"\n{dtype} (weekdays):")
        print(f"  Crashes: pre={pre['crash_total'].mean():.1f}, post={post['crash_total'].mean():.1f}, "
              f"diff={post['crash_total'].mean()-pre['crash_total'].mean():+.1f}")
        print(f"  AM crashes: pre={pre['crash_am'].mean():.1f}, post={post['crash_am'].mean():.1f}, "
              f"diff={post['crash_am'].mean()-pre['crash_am'].mean():+.1f}")
        print(f"  Reddit commute: pre={pre['reddit_commute'].mean():.1f}, post={post['reddit_commute'].mean():.1f}, "
              f"diff={post['reddit_commute'].mean()-pre['reddit_commute'].mean():+.1f}")

    return panel


if __name__ == "__main__":
    panel = build_full_panel()

    print(f"\n{'='*60}")
    print("Panel ready. Now run R script for rdrobust estimation:")
    print(f"  Rscript scripts/05_rd_estimation.R")
    print(f"{'='*60}")
