"""
Pre-analysis: DOW-controlled crash RD around DST transitions.
Run on NYC+Chicago while waiting for Reddit data.
"""

import pandas as pd
import numpy as np
import calendar
from datetime import datetime, timedelta
from pathlib import Path
import json

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
CRASH_DIR = BASE_DIR / "data" / "crashes"
WEATHER_DIR = BASE_DIR / "data" / "weather"
OUTPUT_DIR = BASE_DIR / "data" / "analysis"
RESULTS_DIR = BASE_DIR / "results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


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


def load_and_aggregate_crashes():
    """Load NYC+Chicago crashes and aggregate to city-day with hour breakdown."""
    all_records = []

    # NYC
    nyc_file = CRASH_DIR / "nyc_crashes.csv"
    if nyc_file.exists():
        print("Loading NYC crashes...")
        df = pd.read_csv(nyc_file, low_memory=False,
                         usecols=["crash_date", "crash_time",
                                  "number_of_persons_injured", "number_of_persons_killed",
                                  "number_of_pedestrians_injured", "number_of_cyclist_injured"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
        df["hour"] = pd.to_numeric(df["crash_time"].str.split(":").str[0], errors="coerce")
        df = df.dropna(subset=["date"])
        df["city"] = "nyc"
        df["injured"] = pd.to_numeric(df["number_of_persons_injured"], errors="coerce").fillna(0)
        df["killed"] = pd.to_numeric(df["number_of_persons_killed"], errors="coerce").fillna(0)
        df["ped_cyc_inj"] = (
            pd.to_numeric(df["number_of_pedestrians_injured"], errors="coerce").fillna(0) +
            pd.to_numeric(df["number_of_cyclist_injured"], errors="coerce").fillna(0)
        )

        # Aggregate to city-day
        daily = df.groupby(["date", "city"]).agg(
            total=("injured", "count"),
            injuries=("injured", "sum"),
            fatalities=("killed", "sum"),
            ped_cyc=("ped_cyc_inj", lambda x: (x > 0).sum()),
        ).reset_index()

        # AM subset (6-10)
        am = df[(df["hour"] >= 6) & (df["hour"] < 10)].groupby(["date", "city"]).size().reset_index(name="am_crashes")
        # PM subset (16-19)
        pm = df[(df["hour"] >= 16) & (df["hour"] < 19)].groupby(["date", "city"]).size().reset_index(name="pm_crashes")

        daily = daily.merge(am, on=["date", "city"], how="left")
        daily = daily.merge(pm, on=["date", "city"], how="left")
        daily["am_crashes"] = daily["am_crashes"].fillna(0).astype(int)
        daily["pm_crashes"] = daily["pm_crashes"].fillna(0).astype(int)

        all_records.append(daily)
        print(f"  NYC: {len(df)} crashes -> {len(daily)} city-days")

    # Chicago
    chi_file = CRASH_DIR / "chicago_crashes.csv"
    if chi_file.exists():
        print("Loading Chicago crashes...")
        df = pd.read_csv(chi_file, low_memory=False,
                         usecols=["crash_date", "crash_hour", "injuries_total", "injuries_fatal"])
        df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
        df["hour"] = pd.to_numeric(df["crash_hour"], errors="coerce")
        df = df.dropna(subset=["date"])
        df["city"] = "chicago"
        df["injured"] = pd.to_numeric(df["injuries_total"], errors="coerce").fillna(0)
        df["killed"] = pd.to_numeric(df["injuries_fatal"], errors="coerce").fillna(0)

        daily = df.groupby(["date", "city"]).agg(
            total=("injured", "count"),
            injuries=("injured", "sum"),
            fatalities=("killed", "sum"),
        ).reset_index()
        daily["ped_cyc"] = 0

        am = df[(df["hour"] >= 6) & (df["hour"] < 10)].groupby(["date", "city"]).size().reset_index(name="am_crashes")
        pm = df[(df["hour"] >= 16) & (df["hour"] < 19)].groupby(["date", "city"]).size().reset_index(name="pm_crashes")
        daily = daily.merge(am, on=["date", "city"], how="left")
        daily = daily.merge(pm, on=["date", "city"], how="left")
        daily["am_crashes"] = daily["am_crashes"].fillna(0).astype(int)
        daily["pm_crashes"] = daily["pm_crashes"].fillna(0).astype(int)

        all_records.append(daily)
        print(f"  Chicago: {len(df)} crashes -> {len(daily)} city-days")

    return pd.concat(all_records, ignore_index=True)


def load_weather():
    """Load and merge weather data."""
    dfs = []
    for city in ["nyc", "chicago"]:
        f = WEATHER_DIR / f"{city}_weather.csv"
        if f.exists():
            df = pd.read_csv(f)
            df["date"] = pd.to_datetime(df["date"])
            dfs.append(df)
    if dfs:
        return pd.concat(dfs, ignore_index=True)
    return pd.DataFrame()


def build_dst_panel(crashes, weather):
    """Build panel around DST dates."""
    dst_events = get_dst_dates()

    records = []
    for event in dst_events:
        dst_date = event["date"]
        dst_type = event["type"]
        dst_year = event["year"]

        for delta in range(-21, 22):
            d = dst_date + timedelta(days=delta)
            d_ts = pd.Timestamp(d)

            for city in ["nyc", "chicago"]:
                day_data = crashes[(crashes["date"] == d_ts) & (crashes["city"] == city)]
                if len(day_data) > 0:
                    row = day_data.iloc[0]
                    total = int(row["total"])
                    am = int(row["am_crashes"])
                    pm = int(row["pm_crashes"])
                    injuries = int(row["injuries"])
                    fatalities = int(row["fatalities"])
                else:
                    total = am = pm = injuries = fatalities = 0

                # Weather
                w = weather[(weather["date"] == d_ts) & (weather["city"] == city)]
                tmax = w["tmax"].values[0] if len(w) > 0 and "tmax" in w.columns else np.nan
                tmin = w["tmin"].values[0] if len(w) > 0 and "tmin" in w.columns else np.nan
                precip = w["precip"].values[0] if len(w) > 0 and "precip" in w.columns else np.nan

                records.append({
                    "date": d,
                    "city": city,
                    "dst_type": dst_type,
                    "dst_year": dst_year,
                    "days_from_dst": delta,
                    "post_dst": 1 if delta >= 0 else 0,
                    "dow": d.weekday(),
                    "is_weekend": 1 if d.weekday() >= 5 else 0,
                    "total_crashes": total,
                    "am_crashes": am,
                    "pm_crashes": pm,
                    "injuries": injuries,
                    "fatalities": fatalities,
                    "tmax": tmax,
                    "tmin": tmin,
                    "precip": precip,
                })

    panel = pd.DataFrame(records)
    return panel


def analyze_dow_controlled(panel):
    """DOW-controlled analysis of DST effect on crashes."""
    print("\n" + "="*60)
    print("DOW-CONTROLLED DST CRASH ANALYSIS")
    print("="*60)

    spring = panel[panel["dst_type"] == "spring_forward"].copy()
    fall = panel[panel["dst_type"] == "fall_back"].copy()

    # Pool across cities
    spring_pooled = spring.groupby(["date", "days_from_dst", "post_dst", "dow",
                                     "is_weekend", "dst_year"]).agg(
        total_crashes=("total_crashes", "sum"),
        am_crashes=("am_crashes", "sum"),
        pm_crashes=("pm_crashes", "sum"),
        tmax=("tmax", "mean"),
        precip=("precip", "mean"),
    ).reset_index()

    # ---- Weekday-only analysis (Mon-Fri) ----
    weekday = spring_pooled[spring_pooled["is_weekend"] == 0].copy()

    print(f"\n--- WEEKDAY-ONLY Analysis (Spring Forward) ---")
    print(f"Total weekday observations: {len(weekday)}")

    pre_wd = weekday[weekday["days_from_dst"] < 0]
    # Post: first 5 weekdays after DST (Mon-Fri of the first week)
    post_wd = weekday[(weekday["days_from_dst"] >= 1) & (weekday["days_from_dst"] <= 5)]

    print(f"\nTotal crashes (weekdays only):")
    print(f"  Pre-DST avg:  {pre_wd['total_crashes'].mean():.1f} (n={len(pre_wd)})")
    print(f"  Post-DST Mon-Fri avg: {post_wd['total_crashes'].mean():.1f} (n={len(post_wd)})")
    diff = post_wd['total_crashes'].mean() - pre_wd['total_crashes'].mean()
    pct = diff / pre_wd['total_crashes'].mean() * 100
    print(f"  Difference: {diff:+.1f} ({pct:+.1f}%)")

    print(f"\nAM crashes (6-10 AM, weekdays only):")
    print(f"  Pre-DST avg:  {pre_wd['am_crashes'].mean():.1f}")
    print(f"  Post-DST Mon-Fri avg: {post_wd['am_crashes'].mean():.1f}")
    am_diff = post_wd['am_crashes'].mean() - pre_wd['am_crashes'].mean()
    am_pct = am_diff / pre_wd['am_crashes'].mean() * 100 if pre_wd['am_crashes'].mean() > 0 else 0
    print(f"  Difference: {am_diff:+.1f} ({am_pct:+.1f}%)")

    print(f"\nPM crashes (4-7 PM, weekdays only):")
    print(f"  Pre-DST avg:  {pre_wd['pm_crashes'].mean():.1f}")
    print(f"  Post-DST Mon-Fri avg: {post_wd['pm_crashes'].mean():.1f}")
    pm_diff = post_wd['pm_crashes'].mean() - pre_wd['pm_crashes'].mean()
    print(f"  Difference: {pm_diff:+.1f}")

    # ---- Day-by-day for first week (weekdays) ----
    print(f"\n--- Weekday-by-weekday after spring DST ---")
    for d in range(1, 8):
        day_data = weekday[weekday["days_from_dst"] == d]
        if len(day_data) > 0:
            avg = day_data["total_crashes"].mean()
            am_avg = day_data["am_crashes"].mean()
            dow_name = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][day_data["dow"].mode().values[0]]
            print(f"  Day +{d} ({dow_name}): total={avg:.1f}, AM={am_avg:.1f}")

    # ---- Same analysis for fall ----
    fall_pooled = fall.groupby(["date", "days_from_dst", "post_dst", "dow",
                                 "is_weekend", "dst_year"]).agg(
        total_crashes=("total_crashes", "sum"),
        am_crashes=("am_crashes", "sum"),
    ).reset_index()

    fall_wd = fall_pooled[fall_pooled["is_weekend"] == 0]
    pre_fall = fall_wd[fall_wd["days_from_dst"] < 0]
    post_fall = fall_wd[(fall_wd["days_from_dst"] >= 1) & (fall_wd["days_from_dst"] <= 5)]

    print(f"\n--- FALL BACK (weekdays only) ---")
    print(f"  Pre avg total: {pre_fall['total_crashes'].mean():.1f}")
    print(f"  Post avg total: {post_fall['total_crashes'].mean():.1f}")
    fall_diff = post_fall['total_crashes'].mean() - pre_fall['total_crashes'].mean()
    print(f"  Difference: {fall_diff:+.1f}")

    print(f"\n  Pre avg AM: {pre_fall['am_crashes'].mean():.1f}")
    print(f"  Post avg AM: {post_fall['am_crashes'].mean():.1f}")
    fall_am_diff = post_fall['am_crashes'].mean() - pre_fall['am_crashes'].mean()
    print(f"  AM Difference: {fall_am_diff:+.1f}")

    # ---- Simple regression-based test ----
    print(f"\n--- OLS Pre-test (Spring, weekdays, ±14 days) ---")
    from scipy import stats

    bw14 = weekday[(weekday["days_from_dst"] >= -14) & (weekday["days_from_dst"] <= 14)]
    # Total crashes
    t_stat, p_val = stats.ttest_ind(
        bw14[bw14["post_dst"] == 1]["total_crashes"],
        bw14[bw14["post_dst"] == 0]["total_crashes"]
    )
    print(f"  Total crashes t-test: t={t_stat:.3f}, p={p_val:.4f}")

    # AM crashes
    t_stat_am, p_val_am = stats.ttest_ind(
        bw14[bw14["post_dst"] == 1]["am_crashes"],
        bw14[bw14["post_dst"] == 0]["am_crashes"]
    )
    print(f"  AM crashes t-test: t={t_stat_am:.3f}, p={p_val_am:.4f}")

    # Save results
    results = {
        "spring_weekday_total_diff": diff,
        "spring_weekday_total_pct": pct,
        "spring_weekday_am_diff": am_diff,
        "spring_weekday_am_pct": am_pct,
        "spring_total_ttest_p": p_val,
        "spring_am_ttest_p": p_val_am,
        "fall_weekday_total_diff": fall_diff,
        "fall_weekday_am_diff": fall_am_diff,
        "n_crashes_total": int(panel["total_crashes"].sum()),
        "avg_pooled_crashes_per_day": float(spring_pooled["total_crashes"].mean()),
    }

    with open(RESULTS_DIR / "crash_preanalysis.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to: {RESULTS_DIR / 'crash_preanalysis.json'}")
    return results


def main():
    crashes = load_and_aggregate_crashes()
    weather = load_weather()
    panel = build_dst_panel(crashes, weather)

    panel.to_csv(OUTPUT_DIR / "crash_dst_panel.csv", index=False)
    print(f"\nPanel saved: {len(panel)} rows")

    results = analyze_dow_controlled(panel)

    # Final verdict
    print(f"\n{'='*60}")
    print("CRASH-SIDE GO/NO-GO VERDICT")
    print(f"{'='*60}")
    if abs(results["spring_weekday_am_pct"]) > 3:
        print(f"✅ AM crash effect: {results['spring_weekday_am_pct']:+.1f}% — SIGNAL DETECTED")
    else:
        print(f"⚠️ AM crash effect: {results['spring_weekday_am_pct']:+.1f}% — weak signal")

    if results["spring_am_ttest_p"] < 0.10:
        print(f"✅ AM t-test p={results['spring_am_ttest_p']:.4f} — statistically suggestive")
    else:
        print(f"⚠️ AM t-test p={results['spring_am_ttest_p']:.4f} — not significant (expected with naive t-test)")

    print("\nNote: Formal RD estimation with rdrobust will be more powerful than t-test")


if __name__ == "__main__":
    main()
