"""
Download Reddit subreddit data via Arctic Shift API.
Downloads submissions (posts) for specified subreddits in monthly chunks.
"""

import os
import json
import time
import requests
from pathlib import Path
from datetime import datetime, timedelta

BASE_URL = "https://arctic-shift.photon-reddit.com/api/posts/search"
OUTPUT_DIR = Path("/Users/leida/Cline/social_media_paper_3/data/reddit_pushshift")

# Subreddits to download
CITY_SUBS = [
    "nyc", "chicago", "losangeles", "seattle", "boston",
    "portland", "sanfrancisco", "washingtondc", "philadelphia",
    "atlanta", "denver", "Minneapolis"
]
TRANSPORT_SUBS = ["transit", "bikecommuting"]
ALL_SUBS = CITY_SUBS + TRANSPORT_SUBS

# Date range: focus on DST analysis window 2012-2025
START_YEAR = 2012
END_YEAR = 2025

# DST dates (spring forward = 2nd Sunday of March; fall back = 1st Sunday of November)
# We only need ±30 days around each DST date, but download full months for flexibility

def get_dst_dates(year):
    """Return (spring_forward, fall_back) dates for a given year."""
    import calendar
    # Spring: 2nd Sunday of March
    march_cal = calendar.monthcalendar(year, 3)
    sundays = [week[6] for week in march_cal if week[6] != 0]
    spring = datetime(year, 3, sundays[1])
    # Fall: 1st Sunday of November
    nov_cal = calendar.monthcalendar(year, 11)
    sundays = [week[6] for week in nov_cal if week[6] != 0]
    fall = datetime(year, 11, sundays[0])
    return spring, fall

def download_subreddit_month(subreddit, year, month, max_retries=3):
    """Download all posts from a subreddit for a given month."""
    out_dir = OUTPUT_DIR / subreddit
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{subreddit}_{year}-{month:02d}.json"

    if out_file.exists() and out_file.stat().st_size > 10:
        return 0  # already downloaded

    after = f"{year}-{month:02d}-01"
    if month == 12:
        before = f"{year+1}-01-01"
    else:
        before = f"{year}-{month+1:02d}-01"

    all_posts = []
    last_id = None

    for attempt in range(max_retries):
        try:
            while True:
                params = {
                    "subreddit": subreddit,
                    "after": after,
                    "before": before,
                    "limit": 100,
                    "sort": "asc",
                }
                if last_id:
                    params["after_id"] = last_id

                resp = requests.get(BASE_URL, params=params, timeout=30)
                if resp.status_code == 429:
                    time.sleep(5)
                    continue
                resp.raise_for_status()
                data = resp.json().get("data", [])

                if not data:
                    break

                all_posts.extend(data)
                last_id = data[-1].get("id")
                time.sleep(0.5)  # rate limit

            with open(out_file, 'w') as f:
                json.dump(all_posts, f)
            return len(all_posts)

        except Exception as e:
            print(f"  Retry {attempt+1}/{max_retries} for {subreddit} {year}-{month:02d}: {e}")
            time.sleep(3)
            last_id = None
            all_posts = []

    print(f"  FAILED: {subreddit} {year}-{month:02d}")
    return -1

def get_dst_months(year):
    """Return months that need data (around DST transitions)."""
    # Spring: March (DST in mid-March), need Feb-Apr
    # Fall: November (DST in early Nov), need Oct-Dec
    return [2, 3, 4, 10, 11, 12]

def main():
    print(f"=== Reddit Data Download via Arctic Shift ===")
    print(f"Subs: {len(ALL_SUBS)}, Years: {START_YEAR}-{END_YEAR}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    # Only download DST-relevant months to save time/bandwidth
    total_downloaded = 0
    total_skipped = 0

    for sub in ALL_SUBS:
        print(f"\n--- {sub} ---")
        for year in range(START_YEAR, END_YEAR + 1):
            months = get_dst_months(year)
            for month in months:
                out_file = OUTPUT_DIR / sub / f"{sub}_{year}-{month:02d}.json"
                if out_file.exists() and out_file.stat().st_size > 10:
                    total_skipped += 1
                    continue

                n = download_subreddit_month(sub, year, month)
                if n >= 0:
                    total_downloaded += 1
                    print(f"  {year}-{month:02d}: {n} posts")
                else:
                    print(f"  {year}-{month:02d}: FAILED")
                time.sleep(1)  # be nice to the API

    print(f"\n=== Done: {total_downloaded} months downloaded, {total_skipped} skipped ===")

if __name__ == "__main__":
    main()
