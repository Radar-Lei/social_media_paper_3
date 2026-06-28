# FINAL PROPOSAL — Paper 3

## Title

**"Spring Forward, Speak Up: A Regression Discontinuity Analysis of Daylight Saving Time Transitions on Commute-Related Social Media Discourse and Traffic Crashes"**

## Problem Anchor

> When cities lose one hour of sleep and morning daylight each spring, does the exogenous commuting-risk shock simultaneously manifest in (a) online commute complaints and (b) actual traffic crashes — and if so, do social media signals amplify, attenuate, or faithfully mirror the real safety disruption?

**This is NOT a nowcast validation paper.** It is a quasi-experimental paper that uses DST as a clean exogenous shock to test whether social media commute discourse responds to real commuting-risk changes in a manner consistent with revealed traffic outcomes.

## Core Contribution

1. **First RDD combining social media discourse and actual crash outcomes** around a well-studied exogenous shock (DST transitions)
2. **Dual-outcome estimation** with formally comparable effect sizes: discourse response vs. crash response to the same shock
3. **Methodological template** for transportation researchers to validate social media measures against administrative ground truth using quasi-experimental designs

## Identification Strategy

### Treatment
**Daylight Saving Time transitions** — 2 per year (spring-forward in March, fall-back in November), occurring on exact known dates. The spring transition is the primary treatment (1-hour sleep loss + darkness shift); fall transition serves as falsification/symmetry test.

### Exogeneity Argument
DST dates are set by federal law (Uniform Time Act 1966, Energy Policy Act 2005). The exact Sunday is determined years in advance. Cities cannot self-select into treatment timing. The only concern is anticipation — which we address with a narrow bandwidth.

### Design: Sharp RDD in Time

```
Outcome = f(days_from_DST) + β·1(post_DST) + controls + ε
```

- **Running variable**: calendar day relative to DST transition (centered at 0)
- **Cutoff**: DST Sunday
- **Bandwidth**: ±14 days (primary); ±7 and ±21 (robustness)
- **Estimation**: local-linear RD with triangular kernel (Cattaneo-Idrobo-Titiunik 2024 `rdrobust`)
- **Bias correction**: Calonico-Cattaneo-Titiunik (2014) robust confidence intervals
- **Pooling**: stack all DST events across cities and years for power; cluster SE at city-year level

### Two Outcomes (Jointly Estimated)

**Outcome A — Reddit commute discourse volume**
- Operationalization: daily count of commute-related posts in city subreddits
- Keywords: `commute|commuting|traffic|delay|late|subway|bus|train|carpool|rush hour|road|driving|accident|crash|congestion`
- Split-sample validation: 50% of data for keyword development, 50% for estimation (Egami et al. 2022)
- Normalization: per-1000-total-posts to control for overall sub activity trends

**Outcome B — Police-reported traffic crashes**
- Operationalization: daily crash count, total + morning-commute (6:00-9:59 AM) subset
- Source: city open data portals (see Data section)
- Sub-analysis: pedestrian/cyclist crashes separately (higher DST sensitivity per literature)

### Seemingly Unrelated Regression (SUR)
Estimate both outcomes in a joint system to formally test:
- H₀: β_discourse / β_crashes = 1 (social media faithfully mirrors real risk)
- H₁: β_discourse / β_crashes > 1 (social media amplifies)
- H₂: β_discourse / β_crashes < 1 (social media attenuates)

## Data Assembly

### Reddit Data (Outcome A)
| Source | Subreddits | Time Range | Est. Volume |
|---|---|---|---|
| Pushshift / Arctic Shift | r/nyc, r/chicago, r/losangeles, r/seattle, r/boston, r/portland, r/sanfrancisco, r/washingtondc, r/philadelphia, r/atlanta, r/denver, r/minneapolis + r/transit, r/bikecommuting | 2012-2025 | ~30-40 commute posts/day pooled |
| Download method | Arctic Shift download tool or Academic Torrents (selective sub download) | | |

### Crash Data (Outcome B)
| City | Source | Granularity | URL |
|---|---|---|---|
| **NYC** | NYPD Motor Vehicle Collisions | Date + Time, lat/lon, severity | data.cityofnewyork.us/h9gi-nx95 |
| **Chicago** | Chicago Data Portal Traffic Crashes | Date + Time, lat/lon | data.cityofchicago.org |
| **Los Angeles** | SWITRS (Statewide Integrated Traffic Records) | Date + Time | iswitrs.chp.ca.gov |
| **Seattle** | SDOT Collisions | Date + Time | data.seattle.gov |
| **Boston** | Vision Zero Crash Records | Date + Time | data.boston.gov |
| **Denver** | Denver Open Data Traffic Accidents | Date + Time | denvergov.org/opendata |

### Controls
| Variable | Source | Granularity |
|---|---|---|
| Weather (temp, precip, wind) | NOAA GHCN-Daily | station-day |
| Day-of-week FE | Calendar | day |
| Holiday FE | Federal holidays + school breaks | day |
| City × year FE | — | city-year |
| Overall Reddit activity | Total posts per sub per day | sub-day |

### Sample Size Estimation
- 14 cities × 2 DST events/year × 14 years (2012-2025) × 28-day window = **~10,976 city-event-days**
- Pooled: **~784 event-windows** (14 cities × 28 events × 2 spring/fall)
- After bandwidth restriction (±14 days): ~784 × 28 = ~21,952 obs

## Threat Identification

| Threat | Severity | Mitigation |
|---|---|---|
| **Confound: weather seasonality** | HIGH | Day-of-year + weather controls; March and November have rapid weather shifts → include temperature/precip directly |
| **Confound: spring break / school calendar** | MEDIUM | School holiday FE; placebo test on weeks without DST |
| **Anticipation** | LOW | DST transitions have minimal behavioral anticipation (people don't pre-adjust); narrow bandwidth reduces concern |
| **Spillover (SUTVA)** | LOW | DST is national, no cross-city contamination |
| **Reddit keyword noise** | MEDIUM | Egami split-sample; human validation of 500 random posts; precision/recall table |
| **Multiple testing (2 outcomes × 2 seasons)** | MEDIUM | Pre-register primary (spring AM crashes + commute discourse); report all; Bonferroni adjust |
| **Small cities sparse Reddit** | MEDIUM | Pool cities; present heterogeneity only for top 5 cities with >10 posts/day |

## Differentiation from Existing Work

| Paper | What They Did | How We Differ |
|---|---|---|
| Smith 2016 (AEJ:Applied) | DST 2007 extension × FARS fatal crashes | We use ALL police-reported crashes (10-100× more events) + add Reddit discourse as dual outcome |
| UK RDD (PMC 2022) | DST × UK road casualties RDD | US multi-city; adds social media outcome |
| Idea 8 / paper_1 (author's) | BjTT text → traffic prediction | Completely different: no DST, no RDD, no crashes, no Reddit |
| paper_2 (author's) | Reddit × NYC congestion pricing DiD | Different treatment (DST not policy), different method (RDD not DiD), different outcome (crash not sentiment) |

## Target Venue

**Primary**: Accident Analysis & Prevention (AAP) — IF 6.4, perfectly aligned with crash safety + methodological innovation
**Backup**: Transportation Research Part F: Traffic Psychology and Behaviour — natural fit for discourse + safety
**Stretch**: Transportation Research Part A — if emphasis is on policy implications (DST abolition debate)

## 10-Week Execution Plan

| Week | Task | Deliverable | Go/No-Go |
|---|---|---|---|
| **W1** | Download Reddit subs via Arctic Shift; download NYC + Chicago + LA crash data | Raw data on disk | — |
| **W2** | Build commute keyword list; split-sample validation; daily panel construction | Cleaned panel: city-day × {reddit_commute_count, crash_count, weather, DOW} | **Go/No-Go**: Are there ≥15 commute posts/day pooled? If <5, STOP. |
| **W3** | Implement RD estimation (`rdrobust`); spring-forward primary results | RD plots + point estimates for both outcomes | **Go/No-Go**: Is spring-forward crash effect significant? If not, paper becomes "null + discourse doesn't predict either" |
| **W4** | Fall-back estimation; SUR joint test; heterogeneity (AM vs PM, ped/cyclist) | Full results table | — |
| **W5** | Robustness: bandwidth sensitivity, donut-hole, weather controls, pre-trend | Robustness appendix | — |
| **W6** | Placebo tests: random "fake DST" dates; non-commute Reddit topics as placebo outcome | Placebo table | — |
| **W7** | Morning (6-10AM) vs afternoon sub-analysis; city-level heterogeneity | Mechanism evidence | — |
| **W8** | Figures: RD plots, event-window graphs, SUR coefficient comparison | Publication-quality figures | — |
| **W9** | Draft manuscript | Full paper draft | — |
| **W10** | Internal review; polish; submit | Submission-ready paper | — |

## Go/No-Go Criteria

1. **Week 2**: If pooled commute-keyword posts < 5/day across all cities → data insufficient → PIVOT to Idea 13 (fare mediation)
2. **Week 3**: If spring-forward crash RD is null AND discourse RD is null → both outcomes unresponsive → STOP (document as negative result or pivot)
3. **Week 3**: If crash RD is significant but discourse RD is null → still publishable as "social media does NOT respond to real safety shocks" (cautionary finding)
4. **Week 3**: If discourse RD is significant but crash RD is null → interesting but hard to interpret → investigate data quality

## Expected Contribution Statement (for paper intro)

> This paper makes three contributions. First, we provide the first regression discontinuity analysis that jointly estimates the effect of an exogenous commuting-risk shock (DST transitions) on both social media discourse and actual traffic crashes, using multi-city US data spanning 2012–2025. Second, we introduce a formal framework — seemingly unrelated regression across outcome types — for comparing the magnitude of social media response to administrative safety outcomes, moving beyond the question of "does social media correlate with reality?" to the more precise question of "does it amplify, attenuate, or faithfully mirror real-world changes?" Third, by demonstrating this approach with a well-understood exogenous variation, we provide a replicable template for transportation researchers seeking to validate social media measures against ground truth.
