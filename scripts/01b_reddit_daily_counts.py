"""
Get daily Reddit commute post counts via Arctic Shift aggregate API.
Much faster than downloading all posts — just get daily counts around DST dates.
"""

import requests
import pandas as pd
import calendar
import time
import json
from pathlib import Path
from datetime import datetime, timedelta

OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/reddit_pushshift")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CITY_SUBS = [
    "nyc", "chicago", "losangeles", "seattle", "boston",
    "portland", "sanfrancisco", "washingtondc", "philadelphia",
    "atlanta", "denver", "Minneapolis"
]
TRANSPORT_SUBS = ["transit", "bikecommuting"]
ALL_SUBS = CITY_SUBS + TRANSPORT_SUBS

# Commute-related search terms (OR-separated for API)
COMMUTE_QUERY = "commute OR traffic OR delay OR subway OR bus OR train OR crash OR accident OR congestion OR metro OR highway OR freeway OR gridlock OR CTA OR MBTA OR BART OR MTA OR SEPTA OR MARTA OR transit OR pedestrian OR cyclist"

# Safety-related search terms
SAFETY_QUERY = "unsafe OR crime OR mugged OR scary OR stabbed OR attacked OR assault OR robbery OR shooting OR homeless OR harass"

BASE_URL = "https://arctic-shift.photon-reddit.com/api/posts/search/aggregate"


def get_dst_windows():
    """Generate DST date windows (±25 days) for 2012-2025."""
    windows = []
    for year in range(2012, 2026):
        # Spring forward: 2nd Sunday of March
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [week[6] for week in march_cal if week[6] != 0]
        spring = datetime(year, 3, sundays[1])

        # Fall back: 1st Sunday of November
        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [week[6] for week in nov_cal if week[6] != 0]
        fall = datetime(year, 11, sundays[0])

        for dst_date, dst_type in [(spring, "spring_forward"), (fall, "fall_back")]:
            start = dst_date - timedelta(days=25)
            end = dst_date + timedelta(days=25)
            windows.append({
                "dst_date": dst_date,
                "dst_type": dst_type,
                "year": year,
                "start": start.strftime("%Y-%m-%d"),
                "end": end.strftime("%Y-%m-%d"),
            })
    return windows


def get_daily_counts(subreddit, query, start_date, end_date, max_retries=3):
    """Get daily post counts for a subreddit+query via Arctic Shift aggregate API."""
    for attempt in range(max_retries):
        try:
            params = {
                "subreddit": subreddit,
                "aggregate": "created_utc",
                "frequency": "day",
                "after": start_date,
                "before": end_date,
            }
            if query:
                params["query"] = query

            resp = requests.get(BASE_URL, params=params, timeout=60)

            if resp.status_code == 429:
                time.sleep(10)
                continue

            if "Timeout" in resp.text:
                time.sleep(5)
                continue

            resp.raise_for_status()
            data = resp.json().get("data", [])

            if data is None:
                return {}

            # Parse into date -> count dict
            counts = {}
            for item in data:
                date_str = item["created_utc"][:10]
                counts[date_str] = int(item["count"])
            return counts

        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(3 * (attempt + 1))
            else:
                print(f"    FAILED: {subreddit} {start_date}-{end_date}: {e}")
                return {}

    return {}


def main():
    print("=== Reddit Daily Counts via Arctic Shift API ===")

    windows = get_dst_windows()
    print(f"DST windows: {len(windows)} ({len(windows)//2} spring + {len(windows)//2} fall)")
    print(f"Subreddits: {len(ALL_SUBS)}")

    all_records = []
    total_requests = 0

    for sub in ALL_SUBS:
        print(f"\n--- {sub} ---")

        for win in windows:
            # Get total posts
            total_counts = get_daily_counts(sub, None, win["start"], win["end"])
            time.sleep(1.5)
            total_requests += 1

            # Get commute posts
            commute_counts = get_daily_counts(sub, COMMUTE_QUERY, win["start"], win["end"])
            time.sleep(1.5)
            total_requests += 1

            # Get safety posts
            safety_counts = get_daily_counts(sub, SAFETY_QUERY, win["start"], win["end"])
            time.sleep(1.5)
            total_requests += 1

            # Merge into records
            all_dates = set(list(total_counts.keys()) + list(commute_counts.keys()) + list(safety_counts.keys()))
            for date_str in all_dates:
                all_records.append({
                    "date": date_str,
                    "subreddit": sub,
                    "total_posts": total_counts.get(date_str, 0),
                    "commute_posts": commute_counts.get(date_str, 0),
                    "safety_posts": safety_counts.get(date_str, 0),
                    "dst_date": win["dst_date"].strftime("%Y-%m-%d"),
                    "dst_type": win["dst_type"],
                    "dst_year": win["year"],
                })

            yr = win["year"]
            tp = win["dst_type"][:6]
            n_total = sum(total_counts.values())
            n_commute = sum(commute_counts.values())
            if n_total > 0:
                print(f"  {yr} {tp}: {n_total} total, {n_commute} commute ({n_commute/max(n_total,1)*100:.1f}%)")

            # Periodic save
            if total_requests % 30 == 0:
                print(f"  [{total_requests} API requests so far]")

    # Save results
    df = pd.DataFrame(all_records)
    out_file = OUTPUT_DIR / "reddit_daily_counts.csv"
    df.to_csv(out_file, index=False)

    print(f"\n=== Done ===")
    print(f"Total API requests: {total_requests}")
    print(f"Total records: {len(df)}")
    print(f"Saved to: {out_file}")

    # Summary stats
    if len(df) > 0:
        city_subs = df[df["subreddit"].isin([s.lower() for s in CITY_SUBS])]
        daily_pooled = city_subs.groupby("date").agg(
            total=("total_posts", "sum"),
            commute=("commute_posts", "sum"),
        ).reset_index()

        print(f"\nPooled city subs daily stats:")
        print(f"  Avg total posts/day: {daily_pooled['total'].mean():.1f}")
        print(f"  Avg commute posts/day: {daily_pooled['commute'].mean():.1f}")
        print(f"  Median commute/day: {daily_pooled['commute'].median():.1f}")

        if daily_pooled['commute'].mean() >= 5:
            print("  ✅ GO: Sufficient volume")
        else:
            print("  ⚠️ MARGINAL: Low commute volume")

if __name__ == "__main__":
    main()
