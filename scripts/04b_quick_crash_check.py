"""
Quick Go/No-Go check: Does DST spring-forward show a crash discontinuity
in NYC + Chicago data? (Don't wait for Reddit data)
"""

import pandas as pd
import numpy as np
import calendar
from datetime import datetime, timedelta
from pathlib import Path
import json

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
CRASH_DIR = BASE_DIR / "data" / "crashes"
OUTPUT_DIR = BASE_DIR / "data" / "analysis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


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


def load_crashes():
    all_dfs = []

    # NYC
    nyc_file = CRASH_DIR / "nyc_crashes.csv"
    if nyc_file.exists():
        print("Loading NYC...")
        df = pd.read_csv(nyc_file, low_memory=False,
                         usecols=["crash_date", "crash_time",
                                  "number_of_persons_injured", "number_of_persons_killed",
                                  "number_of_pedestrians_injured", "number_of_cyclist_injured"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce")
        df["hour"] = pd.to_numeric(df["crash_time"].str.split(":").str[0], errors="coerce")
        df["city"] = "nyc"
        df["injuries"] = pd.to_numeric(df["number_of_persons_injured"], errors="coerce").fillna(0)
        df["ped_cyclist"] = (
            pd.to_numeric(df["number_of_pedestrians_injured"], errors="coerce").fillna(0) +
            pd.to_numeric(df["number_of_cyclist_injured"], errors="coerce").fillna(0)
        )
        all_dfs.append(df[["date", "hour", "city", "injuries", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  NYC: {len(df)} crashes")

    # Chicago
    chi_file = CRASH_DIR / "chicago_crashes.csv"
    if chi_file.exists():
        print("Loading Chicago...")
        df = pd.read_csv(chi_file, low_memory=False,
                         usecols=["crash_date", "crash_hour", "injuries_total", "injuries_fatal"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce")
        df["hour"] = pd.to_numeric(df["crash_hour"], errors="coerce")
        df["city"] = "chicago"
        df["injuries"] = pd.to_numeric(df["injuries_total"], errors="coerce").fillna(0)
        df["ped_cyclist"] = 0
        all_dfs.append(df[["date", "hour", "city", "injuries", "ped_cyclist"]].dropna(subset=["date"]))
        print(f"  Chicago: {len(df)} crashes")

    return pd.concat(all_dfs, ignore_index=True)


def main():
    crashes = load_crashes()
    crashes["date"] = crashes["date"].dt.normalize()

    dst_events = get_dst_dates()

    # Build panel around DST dates
    records = []
    for event in dst_events:
        dst_date = event["date"]
        dst_type = event["type"]
        dst_year = event["year"]

        for delta in range(-21, 22):
            d = dst_date + timedelta(days=delta)

            for city in ["nyc", "chicago"]:
                day_crashes = crashes[(crashes["date"] == pd.Timestamp(d)) & (crashes["city"] == city)]
                am_crashes = day_crashes[(day_crashes["hour"] >= 6) & (day_crashes["hour"] < 10)]

                records.append({
                    "date": d,
                    "city": city,
                    "dst_type": dst_type,
                    "dst_year": dst_year,
                    "days_from_dst": delta,
                    "post_dst": 1 if delta >= 0 else 0,
                    "total_crashes": len(day_crashes),
                    "am_crashes": len(am_crashes),
                    "injuries": day_crashes["injuries"].sum(),
                    "ped_cyclist": (day_crashes["ped_cyclist"] > 0).sum(),
                    "dow": d.weekday(),
                })

    panel = pd.DataFrame(records)

    # Pooled daily
    pooled = panel.groupby(["date", "days_from_dst", "post_dst", "dst_type", "dst_year", "dow"]).agg(
        total_crashes=("total_crashes", "sum"),
        am_crashes=("am_crashes", "sum"),
        injuries=("injuries", "sum"),
    ).reset_index()

    print(f"\n=== Panel: {len(panel)} obs, pooled: {len(pooled)} obs ===")

    # Quick descriptive analysis
    spring = pooled[pooled["dst_type"] == "spring_forward"]
    fall = pooled[pooled["dst_type"] == "fall_back"]

    print(f"\n--- SPRING FORWARD ---")
    pre = spring[spring["days_from_dst"] < 0]
    post = spring[(spring["days_from_dst"] >= 0) & (spring["days_from_dst"] <= 7)]
    print(f"Pre-DST avg crashes/day:  {pre['total_crashes'].mean():.1f}")
    print(f"Post-DST avg crashes/day: {post['total_crashes'].mean():.1f}")
    diff = post['total_crashes'].mean() - pre['total_crashes'].mean()
    print(f"Difference: {diff:+.1f}")

    pre_am = spring[spring["days_from_dst"] < 0]
    post_am = spring[(spring["days_from_dst"] >= 0) & (spring["days_from_dst"] <= 7)]
    print(f"\nPre-DST avg AM crashes/day:  {pre_am['am_crashes'].mean():.1f}")
    print(f"Post-DST avg AM crashes/day: {post_am['am_crashes'].mean():.1f}")
    am_diff = post_am['am_crashes'].mean() - pre_am['am_crashes'].mean()
    print(f"AM Difference: {am_diff:+.1f}")

    print(f"\n--- FALL BACK ---")
    pre_f = fall[fall["days_from_dst"] < 0]
    post_f = fall[(fall["days_from_dst"] >= 0) & (fall["days_from_dst"] <= 7)]
    print(f"Pre-DST avg crashes/day:  {pre_f['total_crashes'].mean():.1f}")
    print(f"Post-DST avg crashes/day: {post_f['total_crashes'].mean():.1f}")
    diff_f = post_f['total_crashes'].mean() - pre_f['total_crashes'].mean()
    print(f"Difference: {diff_f:+.1f}")

    # Day-by-day around spring DST
    print(f"\n--- Day-by-day (Spring, pooled NYC+Chicago) ---")
    daily_spring = spring.groupby("days_from_dst")["total_crashes"].mean()
    for d in range(-7, 8):
        val = daily_spring.get(d, 0)
        bar = "█" * int(val / 20)
        marker = " <<<< DST" if d == 0 else ""
        print(f"  Day {d:+3d}: {val:6.1f} {bar}{marker}")

    # AM crashes day-by-day
    print(f"\n--- AM Crashes Day-by-day (Spring) ---")
    daily_am_spring = spring.groupby("days_from_dst")["am_crashes"].mean()
    for d in range(-7, 8):
        val = daily_am_spring.get(d, 0)
        bar = "█" * int(val / 5)
        marker = " <<<< DST" if d == 0 else ""
        print(f"  Day {d:+3d}: {val:5.1f} {bar}{marker}")

    # Save
    panel.to_csv(OUTPUT_DIR / "crash_only_panel.csv", index=False)
    pooled.to_csv(OUTPUT_DIR / "crash_pooled_daily.csv", index=False)

    # Go/No-Go
    print(f"\n=== GO/NO-GO (Crash Side) ===")
    print(f"Avg pooled crashes/day: {pooled['total_crashes'].mean():.1f}")
    if pooled['total_crashes'].mean() >= 100:
        print("✅ GO: Sufficient crash volume")
    else:
        print("⚠️ Check: crash volume may be low")

    if abs(am_diff) > 2:
        print(f"✅ AM crash signal detected: {am_diff:+.1f}")
    else:
        print(f"⚠️ AM crash signal weak: {am_diff:+.1f}")


if __name__ == "__main__":
    main()
