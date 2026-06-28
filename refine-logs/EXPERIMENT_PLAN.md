# EXPERIMENT PLAN — Paper 3: DST RDD

## Claim-Driven Design

| Claim | Required Evidence | Analysis | Kill Condition |
|---|---|---|---|
| C1: DST spring-forward causes a discontinuous increase in morning traffic crashes | Significant positive RD coefficient on AM crash count at DST cutoff | `rdrobust` on pooled city-day panel | p > 0.10 after bias correction → null finding |
| C2: DST spring-forward causes a discontinuous increase in Reddit commute complaints | Significant positive RD coefficient on normalized commute post count | Same `rdrobust` framework | p > 0.10 → discourse unresponsive |
| C3: The discourse response is larger/smaller/equal to the crash response | SUR test of β_discourse / β_crashes ≠ 1 | `systemfit` R package or manual SUR | Ratio CI includes 1 → no amplification/attenuation detected |
| C4: Fall-back transition shows symmetric (opposite sign) or null effects | RD estimation on November transition | Same framework | Asymmetry is interesting, not a kill |
| C5: Effects concentrate in morning commute hours (6-10 AM) | Subgroup RD on AM-only crashes + AM-only Reddit posts | Time-filtered subsets | If AM/PM identical → mechanism unclear |

## Data Pipeline

### Block 1: Reddit Data Download + Processing (W1)

```
Task 1.1: Download Reddit subs via Arctic Shift
  - Tool: arctic-shift.photon-reddit.com/download-tool
  - Subs: nyc, chicago, losangeles, seattle, boston, portland,
          sanfrancisco, washingtondc, philadelphia, atlanta,
          denver, minneapolis, transit, bikecommuting
  - Format: ndjson (zst compressed)
  - Symlink paper_2 data where overlap exists

Task 1.2: Parse and extract daily commute post counts
  - Script: scripts/01_parse_reddit.py
  - Input: ndjson per sub
  - Output: data/processed/reddit_daily_panel.csv
  - Columns: date, subreddit, city, total_posts, commute_posts,
             commute_normalized (per 1000 total)
  - Keyword list: commute|commuting|traffic|delay|late|
                  subway|bus|train|carpool|rush hour|road|
                  driving|accident|crash|congestion|
                  metro|rail|highway|freeway|toll|
                  parking|gridlock|construction|detour

Task 1.3: Split-sample keyword validation (Egami 2022)
  - Split: 50% discovery / 50% estimation
  - On discovery half: refine keyword list, compute precision/recall
    against 500 human-coded random posts
  - On estimation half: run all analyses
```

### Block 2: Crash Data Download + Processing (W1)

```
Task 2.1: Download city crash data
  - NYC: data.cityofnewyork.us API → CSV
  - Chicago: data.cityofchicago.org/Transportation/Traffic-Crashes
  - LA: SWITRS via iswitrs.chp.ca.gov
  - Seattle: data.seattle.gov SDOT Collisions
  - Boston: data.boston.gov Vision Zero
  - Denver: denvergov.org/opendata Traffic Accidents
  - Script: scripts/02_download_crashes.py

Task 2.2: Harmonize crash data to common schema
  - Script: scripts/03_harmonize_crashes.py
  - Output: data/processed/crashes_daily_panel.csv
  - Columns: date, city, hour, total_crashes, am_crashes (6-10),
             ped_cyclist_crashes, injuries, fatalities
  - Aggregate to city-day level
```

### Block 3: Controls + Panel Assembly (W2)

```
Task 3.1: Weather data
  - Source: NOAA GHCN-Daily (free API)
  - Variables: TMAX, TMIN, PRCP, SNOW, AWND
  - One station per city (closest to downtown)
  - Script: scripts/04_download_weather.py

Task 3.2: DST event calendar
  - Spring-forward and fall-back dates 2012-2025
  - Hardcoded lookup table (federal law)
  - Compute running variable: days_from_dst for each obs

Task 3.3: Merge into analysis panel
  - Script: scripts/05_build_panel.py
  - Output: data/analysis/dst_rdd_panel.csv
  - Unit: city × date
  - Filters: ±21 days from any DST transition
  - Add: DOW indicators, holiday FE, city×year FE
```

### Block 4: Primary RD Estimation (W3)

```
Task 4.1: Spring-forward RD — Crash outcome
  - Method: rdrobust (Cattaneo et al.)
  - Bandwidth: MSE-optimal + manual {7, 14, 21}
  - Kernel: triangular (primary), uniform (robustness)
  - Cluster: city × year
  - Sub-outcomes: total crashes, AM crashes, ped/cyclist
  - Script: scripts/06_rd_crashes.R

Task 4.2: Spring-forward RD — Reddit outcome
  - Same rdrobust framework
  - Outcome: commute_normalized
  - Script: scripts/07_rd_reddit.R

Task 4.3: Go/No-Go check
  - If both RD coefficients significant (p < 0.10): PROCEED
  - If crash significant, Reddit null: PROCEED (cautionary paper)
  - If both null: INVESTIGATE bandwidth, keyword, city selection
```

### Block 5: Joint Estimation + Heterogeneity (W4)

```
Task 5.1: SUR (Seemingly Unrelated Regression)
  - Package: systemfit (R) or manual GLS
  - Test: H₀: β_reddit / β_crash = 1
  - Bootstrap CI for ratio

Task 5.2: Fall-back transition
  - Same RD framework on November dates
  - Expect: opposite sign or null (sleep gain, more morning light)

Task 5.3: Heterogeneity
  - By city size (big 5 vs rest)
  - By transit mode share (high-transit vs car-dependent cities)
  - AM (6-10) vs PM (4-7) crashes
  - Weekday only vs all days
```

### Block 6: Robustness (W5-W6)

```
Task 6.1: Bandwidth sensitivity
  - Report results at h = {5, 7, 10, 14, 21} days

Task 6.2: Donut-hole RD
  - Exclude DST Sunday ± 1 day (transition adjustment period)

Task 6.3: Placebo tests
  - (a) Random "fake DST" dates (100 permutations)
  - (b) Non-commute Reddit topics as placebo outcome
        (e.g., "restaurant|food|movie|concert")
  - (c) Placebo cities: Arizona (no DST) + Hawaii (no DST)
        → effect should be zero

Task 6.4: Weather sensitivity
  - Include/exclude weather controls
  - Extreme weather days excluded

Task 6.5: Keyword robustness
  - Broad vs narrow keyword sets
  - Title-only vs title+selftext
```

### Block 7: Figures + Tables (W8)

```
Figure 1: RD plot — crash count (binned scatter + polynomial fit)
Figure 2: RD plot — Reddit commute post count
Figure 3: Event-window graph — daily coefficients ±21 days
Figure 4: SUR coefficient comparison (forest plot)
Figure 5: City-level heterogeneity (coefficient plot)
Figure 6: Spring vs Fall asymmetry
Figure 7: AM vs PM sub-analysis

Table 1: Summary statistics (city × outcome)
Table 2: Main RD results (crash + Reddit, spring)
Table 3: SUR results + ratio test
Table 4: Fall-back results
Table 5: Robustness (bandwidth, donut, weather)
Table 6: Placebo tests
Table A1: Keyword list + validation (precision/recall)
Table A2: City-level individual RD results
```

### Block 8: Writing (W9-W10)

```
Target: ~8,000 words for AAP
Structure:
  1. Introduction (1,500 words)
  2. Background: DST + safety + social media in transport (1,500)
  3. Data and Methods (2,000)
  4. Results (2,000)
  5. Discussion (1,000)
  6. Conclusion (500)

Reference style: APA (AAP requirement)
```

## Compute Budget

| Task | Tool | Estimated Time | GPU? |
|---|---|---|---|
| Reddit parsing | Python (pandas) | 2-4 hours | NO |
| Crash data cleaning | Python | 1-2 hours | NO |
| Keyword validation (500 posts) | Manual + LLM API | 3-4 hours | NO (API ~$5) |
| RD estimation | R (`rdrobust`) | ~10 minutes | NO |
| SUR estimation | R (`systemfit`) | ~5 minutes | NO |
| Placebo permutations (100) | R | ~30 minutes | NO |
| Figure generation | R (ggplot2) | 2-3 hours | NO |
| **Total compute** | | **~12 hours active** | **ZERO GPU** |

## Fallback Plan

If Idea 9 fails at Week 2/3 Go/No-Go:
→ **Pivot to Idea 13** (fare mediation, revised per reviewer to staggered event study + discourse as channel evidence)
→ Fare event identification can begin in parallel during W1-2
