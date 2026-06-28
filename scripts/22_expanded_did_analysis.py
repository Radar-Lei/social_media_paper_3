"""
Round 5: Expanded DiD Analysis with Control Group

Upgrades from fragile 3-city local event study (scored 5.5/10) to proper DiD
with non-DST control group (target: 7+/10).

Key changes:
  - 7 cities instead of 3 (NYC, Chicago, LA, Seattle, Boston, Denver + Tempe)
  - Tempe, AZ as non-DST control (Arizona doesn't observe DST)
  - DiD interaction: post × dst_city is the causal estimand
  - Event study with control group for parallel trends validation
  - Comprehensive robustness: bandwidth, leave-one-out, Poisson, placebo

Output:
  - data/analysis/expanded_panel.csv
  - results/round5_expanded_did.json
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
import json
import calendar
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
ANALYSIS_DIR = BASE_DIR / "data" / "analysis"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)

DST_CITIES = ["nyc", "chicago", "losangeles", "seattle", "boston", "denver"]
NON_DST_CITIES = ["tempe"]
ALL_CITIES = DST_CITIES + NON_DST_CITIES

# ============================================================
# PART 1: BUILD EXPANDED PANEL
# ============================================================
print("=" * 70)
print("PART 1: LOADING AND STANDARDIZING CRASH DATA (7 CITIES)")
print("=" * 70)

# --- NYC ---
nyc = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_time"])
nyc["date"] = pd.to_datetime(nyc["crash_date"], errors="coerce").dt.normalize()
nyc["hour"] = pd.to_numeric(nyc["crash_time"].str.split(":").str[0], errors="coerce")
nyc = nyc.dropna(subset=["date"])
nyc["city"] = "nyc"
print(f"  NYC: {len(nyc):,} records, {nyc['date'].min().date()} - {nyc['date'].max().date()}")

# --- Chicago ---
chi = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_hour"])
chi["date"] = pd.to_datetime(chi["crash_date"], errors="coerce").dt.normalize()
chi["hour"] = pd.to_numeric(chi["crash_hour"], errors="coerce")
chi = chi.dropna(subset=["date"])
chi["city"] = "chicago"
print(f"  Chicago: {len(chi):,} records, {chi['date'].min().date()} - {chi['date'].max().date()}")

# --- LA ---
la = pd.read_csv(BASE_DIR / "data/crashes/la_crashes.csv", low_memory=False)
la["date"] = pd.to_datetime(la["date_occ"], errors="coerce").dt.normalize()
la["hour"] = pd.to_numeric(la["time_occ"].astype(str).str.zfill(4).str[:2], errors="coerce")
la = la.dropna(subset=["date"])
la["city"] = "losangeles"
print(f"  LA: {len(la):,} records, {la['date'].min().date()} - {la['date'].max().date()}")

# --- Tempe (NON-DST CONTROL) ---
tempe = pd.read_csv(BASE_DIR / "data/crashes/tempe_crashes.csv", low_memory=False)
tempe["datetime"] = pd.to_datetime(tempe["DateTime"], unit="ms", errors="coerce")
tempe["date"] = tempe["datetime"].dt.normalize()
tempe["hour"] = tempe["datetime"].dt.hour
tempe = tempe.dropna(subset=["date"])
tempe["city"] = "tempe"
print(f"  Tempe: {len(tempe):,} records, {tempe['date'].min().date()} - {tempe['date'].max().date()}")

# --- Seattle ---
sea = pd.read_csv(BASE_DIR / "data/crashes/seattle_crashes.csv", low_memory=False)
sea["datetime"] = pd.to_datetime(sea["INCDTTM"], errors="coerce")
sea["date"] = sea["datetime"].dt.normalize()
sea["hour"] = sea["datetime"].dt.hour
sea = sea.dropna(subset=["date"])
sea["city"] = "seattle"
print(f"  Seattle: {len(sea):,} records, {sea['date'].min().date()} - {sea['date'].max().date()}")

# --- Boston ---
bos = pd.read_csv(BASE_DIR / "data/crashes/boston_crashes.csv", low_memory=False)
bos["datetime"] = pd.to_datetime(bos["dispatch_ts"], errors="coerce", utc=True)
bos["datetime"] = bos["datetime"].dt.tz_convert(None)  # strip tz
bos["date"] = bos["datetime"].dt.normalize()
bos["hour"] = bos["datetime"].dt.hour
bos = bos.dropna(subset=["date"])
bos["city"] = "boston"
print(f"  Boston: {len(bos):,} records, {bos['date'].min().date()} - {bos['date'].max().date()}")

# --- Denver ---
den = pd.read_csv(BASE_DIR / "data/crashes/denver_crashes.csv", low_memory=False)
den["datetime"] = pd.to_datetime(den["first_occurrence_date"], unit="ms", errors="coerce")
den["date"] = den["datetime"].dt.normalize()
den["hour"] = den["datetime"].dt.hour
den = den.dropna(subset=["date"])
den["city"] = "denver"
print(f"  Denver: {len(den):,} records, {den['date'].min().date()} - {den['date'].max().date()}")

# --- Combine all ---
raw = pd.concat([
    nyc[["date", "hour", "city"]],
    chi[["date", "hour", "city"]],
    la[["date", "hour", "city"]],
    tempe[["date", "hour", "city"]],
    sea[["date", "hour", "city"]],
    bos[["date", "hour", "city"]],
    den[["date", "hour", "city"]],
])
print(f"\n  Total raw records: {len(raw):,}")

# Aggregate to city-day level
print("\nAggregating to city-day level...")
daily = raw.groupby(["date", "city"]).agg(total=("hour", "count")).reset_index()
am = raw[(raw["hour"] >= 6) & (raw["hour"] < 10)].groupby(["date", "city"]).size().reset_index(name="am")
pm = raw[(raw["hour"] >= 16) & (raw["hour"] < 19)].groupby(["date", "city"]).size().reset_index(name="pm")
daily = daily.merge(am, on=["date", "city"], how="left").merge(pm, on=["date", "city"], how="left")
daily["am"] = daily["am"].fillna(0).astype(int)
daily["pm"] = daily["pm"].fillna(0).astype(int)
print(f"  City-day observations: {len(daily):,}")

# --- DST dates ---
def get_dst_events():
    events = []
    for year in range(2012, 2026):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6] != 0]
        spring = datetime(year, 3, sundays[1])
        nov_cal = calendar.monthcalendar(year, 11)
        sundays_n = [w[6] for w in nov_cal if w[6] != 0]
        fall = datetime(year, 11, sundays_n[0])
        events.append({"date": spring, "type": "spring", "year": year})
        events.append({"date": fall, "type": "fall", "year": year})
    return events

dst_events = get_dst_events()

# --- Build panel within DST windows ---
print("\nBuilding panel within DST windows (bw=14)...")
BW_MAX = 21  # store wider window, filter later

rows = []
n_expected = 0
n_found = 0

for ev in dst_events:
    for delta in range(-BW_MAX, BW_MAX + 1):
        d = ev["date"] + timedelta(days=delta)
        for city in ALL_CITIES:
            n_expected += 1
            dd = daily[(daily["date"] == pd.Timestamp(d)) & (daily["city"] == city)]
            if len(dd) == 0:
                continue  # drop missing, don't zero-fill
            n_found += 1
            row = dd.iloc[0]
            rows.append({
                "date": d,
                "city": city,
                "dst_type": ev["type"],
                "dst_year": ev["year"],
                "days_from_dst": delta,
                "post": 1 if delta > 0 else 0,
                "is_spring": 1 if ev["type"] == "spring" else 0,
                "dst_city": 1 if city in DST_CITIES else 0,
                "dow": d.weekday(),
                "is_weekend": 1 if d.weekday() >= 5 else 0,
                "year": ev["year"],
                "total": int(row["total"]),
                "am": int(row["am"]),
                "pm": int(row["pm"]),
            })

panel = pd.DataFrame(rows)
panel["city_year"] = panel["city"] + "_" + panel["dst_year"].astype(str)

print(f"  Expected obs (all cities, bw={BW_MAX}): {n_expected:,}")
print(f"  Actual obs (data available):    {n_found:,}")
print(f"  Missing rate: {(n_expected - n_found)/n_expected*100:.1f}%")

# --- Merge weather ---
print("\nMerging weather data...")
weather_dfs = []
city_weather_map = {
    "nyc": "nyc", "chicago": "chicago", "losangeles": "losangeles",
    "seattle": "seattle", "boston": "boston", "denver": "denver", "tempe": "tempe"
}
for city, wfile in city_weather_map.items():
    wdf = pd.read_csv(BASE_DIR / f"data/weather/{wfile}_weather.csv")
    wdf["date"] = pd.to_datetime(wdf["date"])
    wdf["city"] = city
    # Standardize columns
    for col in ["tmax", "tmin", "precip", "wind_max"]:
        if col not in wdf.columns:
            wdf[col] = np.nan
    weather_dfs.append(wdf[["date", "city", "tmax", "tmin", "precip", "wind_max"]])

weather = pd.concat(weather_dfs)
panel["date"] = pd.to_datetime(panel["date"])
panel = panel.merge(weather, on=["date", "city"], how="left")

# Fill weather NaN with city means (minor)
for col in ["tmax", "tmin", "precip", "wind_max"]:
    panel[col] = panel[col].fillna(panel.groupby("city")[col].transform("mean"))

# Save expanded panel
panel.to_csv(ANALYSIS_DIR / "expanded_panel.csv", index=False)
print(f"  Panel saved: {len(panel):,} observations")
print(f"  Cities: {panel['city'].nunique()}")
print(f"  DST cities: {panel[panel['dst_city']==1]['city'].nunique()}, "
      f"Control: {panel[panel['dst_city']==0]['city'].nunique()}")

# ============================================================
# PART 5: DESCRIPTIVE STATISTICS (do first for context)
# ============================================================
print(f"\n{'='*70}")
print("PART 5: DESCRIPTIVE STATISTICS")
print("=" * 70)

panel_summary = {}
for city in ALL_CITIES:
    cp = panel[panel["city"] == city]
    if len(cp) == 0:
        continue
    panel_summary[city] = {
        "n_obs": len(cp),
        "date_min": str(cp["date"].min().date()),
        "date_max": str(cp["date"].max().date()),
        "mean_total": round(float(cp["total"].mean()), 1),
        "std_total": round(float(cp["total"].std()), 1),
        "mean_am": round(float(cp["am"].mean()), 1),
        "mean_pm": round(float(cp["pm"].mean()), 1),
        "dst_city": int(cp["dst_city"].iloc[0]),
    }
    print(f"  {city:12s}: n={len(cp):5d}, mean_total={cp['total'].mean():7.1f}, "
          f"range={cp['date'].min().date()} to {cp['date'].max().date()}")

# Pre/post means by treatment status
spring14 = panel[(panel["is_spring"] == 1) & (abs(panel["days_from_dst"]) <= 14)].copy()
pre_post = {}
for label, mask in [("DST cities", spring14["dst_city"] == 1),
                     ("Control (Tempe)", spring14["dst_city"] == 0)]:
    sub = spring14[mask]
    pre = sub[sub["post"] == 0]
    post = sub[sub["post"] == 1]
    pre_post[label] = {
        "pre_mean_total": round(float(pre["total"].mean()), 2),
        "post_mean_total": round(float(post["total"].mean()), 2),
        "diff": round(float(post["total"].mean() - pre["total"].mean()), 2),
        "pre_n": len(pre), "post_n": len(post)
    }
    print(f"  {label}: pre={pre['total'].mean():.1f}, post={post['total'].mean():.1f}, "
          f"diff={post['total'].mean() - pre['total'].mean():+.1f}")

results = {
    "panel_summary": panel_summary,
    "pre_post_means": pre_post,
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_fe_dummies(data, col, prefix):
    """Create dummies from a column, drop first for identification."""
    vals = data[col].astype(str)
    dummies = pd.get_dummies(vals, prefix=prefix, drop_first=True, dtype=float)
    return dummies.reset_index(drop=True)


def did_regression(data, y_col, bw=14, weather_ctrl=False):
    """
    DiD regression: Y = post + post*dst_city + city_FE + year_FE + dow_FE + [weather]

    Note: dst_city main effect is absorbed by city FE (perfect collinearity).
    The key estimand is the post*dst_city interaction (beta_3).
    Cluster SEs at city_year level for sufficient clusters.
    """
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    if len(sub) < 20:
        return None

    # Ensure city_year exists
    if "city_year" not in sub.columns:
        sub["city_year"] = sub["city"] + "_" + sub["year"].astype(str)

    # Treatment interaction
    sub["post_x_dst"] = sub["post"] * sub["dst_city"]

    # Build X matrix: post + interaction + city FE + year FE + dow FE
    # dst_city is absorbed by city FE, so we omit it
    parts = [sub[["post", "post_x_dst"]].reset_index(drop=True)]
    parts.append(make_fe_dummies(sub, "city", "c"))
    parts.append(make_fe_dummies(sub, "year", "y"))
    parts.append(make_fe_dummies(sub, "dow", "d"))

    if weather_ctrl:
        parts.append(sub[["tmax", "tmin", "precip", "wind_max"]].fillna(0).reset_index(drop=True))

    X = sm.add_constant(pd.concat(parts, axis=1))
    y = sub[y_col].values.astype(float)

    # Cluster at city_year level (more clusters = better inference)
    cluster_groups = sub["city_year"].values
    n_clusters = len(np.unique(cluster_groups))

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': cluster_groups})

    ci = model.conf_int().loc["post_x_dst"]
    mean_y_dst = sub[sub["dst_city"] == 1][y_col].mean()
    coef = float(model.params["post_x_dst"])
    pct = coef / mean_y_dst * 100 if mean_y_dst > 0 else 0

    return {
        "coef": coef,
        "se": float(model.bse["post_x_dst"]),
        "pval": float(model.pvalues["post_x_dst"]),
        "ci_l": float(ci[0]),
        "ci_u": float(ci[1]),
        "n": len(sub),
        "n_clusters": n_clusters,
        "pct": round(pct, 2),
        "mean_y_dst": round(float(mean_y_dst), 2),
        "coef_post": float(model.params["post"]),
        "pval_post": float(model.pvalues["post"]),
        "r2": round(float(model.rsquared), 4),
    }


def event_study_did(data, y_col, bw=14):
    """
    Event study with control group:
    Y_ct = sum_k beta_k * (1{Day=k} * DST_c) + sum_k gamma_k * 1{Day=k}
           + city_FE + year_FE + dow_FE
    Reference: day = -1
    """
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    if len(sub) < 50:
        return None, None

    # Day dummies (exclude -1 as reference)
    days = sorted(sub["days_from_dst"].unique())
    days_no_ref = [d for d in days if d != -1]

    # Create day dummies and interactions
    day_parts = []
    interaction_parts = []
    day_col_names = []
    int_col_names = []
    for d in days_no_ref:
        col_name = f"day_{d}"
        int_name = f"day_{d}_x_dst"
        sub[col_name] = (sub["days_from_dst"] == d).astype(float)
        sub[int_name] = sub[col_name] * sub["dst_city"]
        day_col_names.append(col_name)
        int_col_names.append(int_name)

    parts = [
        sub[int_col_names].reset_index(drop=True),
        sub[day_col_names].reset_index(drop=True),
        make_fe_dummies(sub, "city", "c"),
        make_fe_dummies(sub, "year", "y"),
    ]
    X = sm.add_constant(pd.concat(parts, axis=1))
    y = sub[y_col].values.astype(float)

    if "city_year" not in sub.columns:
        sub["city_year"] = sub["city"] + "_" + sub["year"].astype(str)
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': sub["city_year"].values})

    # Extract interaction coefficients
    es_results = []
    for d in days_no_ref:
        name = f"day_{d}_x_dst"
        if name in model.params.index:
            ci = model.conf_int().loc[name]
            es_results.append({
                "day": d,
                "coef": float(model.params[name]),
                "se": float(model.bse[name]),
                "pval": float(model.pvalues[name]),
                "ci_l": float(ci[0]),
                "ci_u": float(ci[1]),
            })

    # Add reference day = -1 with zero
    es_results.append({"day": -1, "coef": 0, "se": 0, "pval": 1, "ci_l": 0, "ci_u": 0})
    es_results.sort(key=lambda x: x["day"])

    # Pre-trend test: joint F-test on pre-period interaction coefficients
    pre_cols = [f"day_{d}_x_dst" for d in days_no_ref if d < -1]
    pre_cols_in_model = [c for c in pre_cols if c in model.params.index]

    pre_trend = None
    if len(pre_cols_in_model) >= 2:
        try:
            r_matrix = np.zeros((len(pre_cols_in_model), len(model.params)))
            for i, col in enumerate(pre_cols_in_model):
                idx = list(model.params.index).index(col)
                r_matrix[i, idx] = 1
            f_result = model.f_test(r_matrix)
            pre_trend = {
                "F_stat": round(float(f_result.fvalue), 4),
                "p_value": round(float(f_result.pvalue), 4),
                "df": len(pre_cols_in_model),
            }
        except Exception as e:
            print(f"    Pre-trend F-test failed: {e}")
            pre_trend = {"F_stat": None, "p_value": None, "df": len(pre_cols_in_model),
                          "error": str(e)}

    return es_results, pre_trend


# ============================================================
# PART 2: DiD WITH CONTROL GROUP (MAIN ANALYSIS)
# ============================================================
print(f"\n{'='*70}")
print("PART 2: DiD WITH CONTROL GROUP (MAIN ANALYSIS)")
print("=" * 70)

spring = panel[panel["is_spring"] == 1].copy()
fall = panel[panel["is_spring"] == 0].copy()

# --- Spring specifications ---
print("\n--- Spring DST (bw=14) ---")
for label, col, key in [("Total crashes", "total", "did_spring_total"),
                          ("AM crashes (6-10)", "am", "did_spring_am"),
                          ("PM crashes (16-19)", "pm", "did_spring_pm")]:
    r = did_regression(spring, col, bw=14)
    if r:
        sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
        print(f"  {label:25s}: coef={r['coef']:+8.2f} ({r['pct']:+.1f}%) "
              f"[{r['ci_l']:+.1f}, {r['ci_u']:+.1f}] p={r['pval']:.4f} {sig} "
              f"n={r['n']} clusters={r['n_clusters']}")
        results[key] = r

# Spring with weather
r_w = did_regression(spring, "total", bw=14, weather_ctrl=True)
if r_w:
    sig = "***" if r_w["pval"] < 0.01 else "**" if r_w["pval"] < 0.05 else "*" if r_w["pval"] < 0.10 else ""
    print(f"  {'Total + weather':25s}: coef={r_w['coef']:+8.2f} ({r_w['pct']:+.1f}%) "
          f"p={r_w['pval']:.4f} {sig} n={r_w['n']}")
    results["did_spring_weather"] = r_w

# --- Fall specifications ---
print("\n--- Fall DST (bw=14) ---")
for label, col, key in [("Total crashes", "total", "did_fall_total"),
                          ("AM crashes (6-10)", "am", "did_fall_am")]:
    r = did_regression(fall, col, bw=14)
    if r:
        sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
        print(f"  {label:25s}: coef={r['coef']:+8.2f} ({r['pct']:+.1f}%) "
              f"[{r['ci_l']:+.1f}, {r['ci_u']:+.1f}] p={r['pval']:.4f} {sig} "
              f"n={r['n']} clusters={r['n_clusters']}")
        results[key] = r

# --- Spring-Fall interaction (three-way) ---
print("\n--- Spring-Fall Interaction (three-way) ---")
pooled = panel[abs(panel["days_from_dst"]) <= 14].copy().reset_index(drop=True)
pooled["post_x_dst"] = pooled["post"] * pooled["dst_city"]
pooled["post_x_spring"] = pooled["post"] * pooled["is_spring"]
pooled["dst_x_spring"] = pooled["dst_city"] * pooled["is_spring"]
pooled["triple"] = pooled["post"] * pooled["dst_city"] * pooled["is_spring"]

# Note: dst_city and dst_x_spring are absorbed by city FE; is_spring absorbed by
# the combination of year FE + calendar date structure. Keep only non-collinear terms.
pooled["city_year"] = pooled["city"] + "_" + pooled["year"].astype(str)
parts_3w = [
    pooled[["post", "post_x_dst", "post_x_spring", "triple"]].reset_index(drop=True),
    make_fe_dummies(pooled, "city", "c"),
    make_fe_dummies(pooled, "year", "y"),
    make_fe_dummies(pooled, "dow", "d"),
]
X_3w = sm.add_constant(pd.concat(parts_3w, axis=1))
model_3w = sm.OLS(pooled["total"].values.astype(float), X_3w).fit(
    cov_type='cluster', cov_kwds={'groups': pooled["city_year"].values})

triple_ci = model_3w.conf_int().loc["triple"]
print(f"  post x dst_city x is_spring: coef={model_3w.params['triple']:+.2f} "
      f"p={model_3w.pvalues['triple']:.4f}")
print(f"  post x dst_city (fall base): coef={model_3w.params['post_x_dst']:+.2f} "
      f"p={model_3w.pvalues['post_x_dst']:.4f}")

results["spring_fall_interaction"] = {
    "coef_triple": float(model_3w.params["triple"]),
    "se_triple": float(model_3w.bse["triple"]),
    "pval_triple": float(model_3w.pvalues["triple"]),
    "ci_l_triple": float(triple_ci[0]),
    "ci_u_triple": float(triple_ci[1]),
    "coef_post_x_dst": float(model_3w.params["post_x_dst"]),
    "pval_post_x_dst": float(model_3w.pvalues["post_x_dst"]),
    "n": len(pooled),
}

# ============================================================
# PART 3: EVENT STUDY WITH CONTROL GROUP
# ============================================================
print(f"\n{'='*70}")
print("PART 3: EVENT STUDY WITH CONTROL GROUP")
print("=" * 70)

for label, data_sub, y_col, key in [
    ("Spring total", spring, "total", "event_study_spring"),
    ("Spring PM", spring, "pm", "event_study_spring_pm"),
    ("Fall total", fall, "total", "event_study_fall"),
]:
    print(f"\n  {label}...")
    es, pt = event_study_did(data_sub, y_col, bw=14)
    if es:
        results[key] = es
        if pt:
            print(f"    Pre-trend F-test: F={pt['F_stat']}, p={pt['p_value']}, df={pt['df']}")
            if key == "event_study_spring":
                results["pre_trend_test"] = pt
            results[f"pre_trend_{key}"] = pt
        # Show a few key days
        for entry in es:
            if entry["day"] in [-7, -1, 0, 1, 3, 7]:
                sig = "*" if entry["pval"] < 0.10 else ""
                print(f"    day {entry['day']:+3d}: {entry['coef']:+7.2f} (se={entry['se']:.2f}) "
                      f"p={entry['pval']:.3f} {sig}")

# ============================================================
# PART 4: ROBUSTNESS
# ============================================================
print(f"\n{'='*70}")
print("PART 4: ROBUSTNESS CHECKS")
print("=" * 70)

# --- 4.1 Bandwidth sensitivity ---
print("\n--- 4.1 Bandwidth Sensitivity (spring, total) ---")
bw_results = []
for bw in [7, 10, 14, 21]:
    r = did_regression(spring, "total", bw=bw)
    if r:
        sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
        print(f"  bw={bw:2d}: coef={r['coef']:+8.2f} ({r['pct']:+.1f}%) "
              f"p={r['pval']:.4f} {sig} n={r['n']}")
        bw_results.append({"bw": bw, **r})
results["bandwidth_sensitivity"] = bw_results

# --- 4.2 Leave-one-out ---
print("\n--- 4.2 Leave-One-Out (spring, bw=14) ---")
loo_results = {}
for drop_city in ALL_CITIES:
    loo_data = spring[spring["city"] != drop_city]
    r = did_regression(loo_data, "total", bw=14)
    if r:
        sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
        note = " [CONTROL DROPPED]" if drop_city == "tempe" else ""
        print(f"  Drop {drop_city:12s}: coef={r['coef']:+8.2f} p={r['pval']:.4f} {sig} "
              f"n={r['n']}{note}")
        loo_results[drop_city] = r
results["leave_one_out"] = loo_results

# --- 4.3 Poisson ---
print("\n--- 4.3 Poisson Regression (spring, bw=14) ---")
try:
    sub_p = spring[abs(spring["days_from_dst"]) <= 14].copy().reset_index(drop=True)
    sub_p["post_x_dst"] = sub_p["post"] * sub_p["dst_city"]
    # dst_city absorbed by city FE
    parts_p = [
        sub_p[["post", "post_x_dst"]].reset_index(drop=True),
        make_fe_dummies(sub_p, "city", "c"),
        make_fe_dummies(sub_p, "year", "y"),
        make_fe_dummies(sub_p, "dow", "d"),
    ]
    X_p = sm.add_constant(pd.concat(parts_p, axis=1))
    y_p = sub_p["total"].values.astype(float)

    poisson_model = sm.GLM(y_p, X_p, family=sm.families.Poisson()).fit()
    # Robust SEs
    poisson_robust = sm.GLM(y_p, X_p, family=sm.families.Poisson()).fit(cov_type='HC1')

    ci_pois = poisson_robust.conf_int().loc["post_x_dst"]
    coef_pois = float(poisson_robust.params["post_x_dst"])
    pct_pois = (np.exp(coef_pois) - 1) * 100
    sig = "***" if poisson_robust.pvalues["post_x_dst"] < 0.01 else \
          "**" if poisson_robust.pvalues["post_x_dst"] < 0.05 else \
          "*" if poisson_robust.pvalues["post_x_dst"] < 0.10 else ""
    print(f"  Poisson: coef={coef_pois:+.4f} (IRR-1={pct_pois:+.1f}%) "
          f"p={poisson_robust.pvalues['post_x_dst']:.4f} {sig} n={len(sub_p)}")
    results["poisson"] = {
        "coef": coef_pois,
        "se": float(poisson_robust.bse["post_x_dst"]),
        "pval": float(poisson_robust.pvalues["post_x_dst"]),
        "ci_l": float(ci_pois[0]),
        "ci_u": float(ci_pois[1]),
        "irr_minus_1_pct": round(pct_pois, 2),
        "n": len(sub_p),
        "method": "poisson_glm_hc1",
    }
except Exception as e:
    print(f"  Poisson failed: {e}")
    results["poisson"] = {"error": str(e)}

# --- 4.4 Placebo dates ---
print("\n--- 4.4 Placebo Tests (shifted DST dates) ---")
placebo_results = []
for shift in [-14, -7, 7, 14]:
    # Shift DST dates
    placebo_rows = []
    for ev in dst_events:
        if ev["type"] != "spring":
            continue
        fake_dst = ev["date"] + timedelta(days=shift)
        for delta in range(-14, 15):
            d = fake_dst + timedelta(days=delta)
            for city in ALL_CITIES:
                dd = daily[(daily["date"] == pd.Timestamp(d)) & (daily["city"] == city)]
                if len(dd) == 0:
                    continue
                row = dd.iloc[0]
                placebo_rows.append({
                    "date": d, "city": city,
                    "days_from_dst": delta,
                    "post": 1 if delta > 0 else 0,
                    "dst_city": 1 if city in DST_CITIES else 0,
                    "dow": d.weekday(),
                    "year": ev["year"],
                    "city_year": city + "_" + str(ev["year"]),
                    "total": int(row["total"]),
                })

    if len(placebo_rows) < 50:
        continue
    placebo_df = pd.DataFrame(placebo_rows)
    r = did_regression(placebo_df, "total", bw=14)
    if r:
        sig = "*" if r["pval"] < 0.10 else ""
        print(f"  Shift={shift:+3d} days: coef={r['coef']:+8.2f} p={r['pval']:.4f} {sig} n={r['n']}")
        placebo_results.append({"shift_days": shift, **r})
results["placebo"] = placebo_results

# --- 4.5 Old spec (no control group, original 3 cities) ---
print("\n--- 4.5 Original Spec (3 cities, no control, for comparison) ---")
old_cities = ["nyc", "chicago", "losangeles"]
old_spring = spring[spring["city"].isin(old_cities)].copy()
sub_old = old_spring[abs(old_spring["days_from_dst"]) <= 14].copy().reset_index(drop=True)

if len(sub_old) > 50:
    sub_old["post5"] = ((sub_old["days_from_dst"] >= 1) & (sub_old["days_from_dst"] <= 5)).astype(float)
    parts_old = [
        sub_old[["post5"]].reset_index(drop=True),
        make_fe_dummies(sub_old, "city_year", "cy"),
        make_fe_dummies(sub_old, "dow", "d"),
    ]
    X_old = sm.add_constant(pd.concat(parts_old, axis=1))
    model_old = sm.OLS(sub_old["total"].values.astype(float), X_old).fit(
        cov_type='cluster', cov_kwds={'groups': sub_old["city_year"].values})
    ci_old = model_old.conf_int().loc["post5"]
    mean_old = sub_old["total"].mean()
    coef_old = float(model_old.params["post5"])
    sig = "***" if model_old.pvalues["post5"] < 0.01 else \
          "**" if model_old.pvalues["post5"] < 0.05 else \
          "*" if model_old.pvalues["post5"] < 0.10 else ""
    print(f"  Old spec (post1-5): coef={coef_old:+.2f} ({coef_old/mean_old*100:+.1f}%) "
          f"p={model_old.pvalues['post5']:.4f} {sig} n={len(sub_old)}")
    results["old_spec_no_control"] = {
        "coef": coef_old,
        "se": float(model_old.bse["post5"]),
        "pval": float(model_old.pvalues["post5"]),
        "ci_l": float(ci_old[0]),
        "ci_u": float(ci_old[1]),
        "n": len(sub_old),
        "pct": round(coef_old / mean_old * 100, 2),
        "mean": round(mean_old, 2),
        "note": "Original 3-city spec without control group, post=days 1-5",
    }

# ============================================================
# SAVE ALL RESULTS
# ============================================================
print(f"\n{'='*70}")
print("SAVING RESULTS")
print("=" * 70)

with open(RESULTS_DIR / "round5_expanded_did.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print(f"  Saved: {RESULTS_DIR / 'round5_expanded_did.json'}")

# ============================================================
# FINAL SUMMARY
# ============================================================
print(f"\n{'='*70}")
print("FINAL SUMMARY: KEY RESULTS")
print("=" * 70)

print("\n  [1] DiD Spring Total (post x dst_city, bw=14):")
if "did_spring_total" in results:
    r = results["did_spring_total"]
    sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else "n.s."
    print(f"      Coefficient: {r['coef']:+.2f} ({r['pct']:+.1f}% of DST-city mean)")
    print(f"      95% CI: [{r['ci_l']:+.1f}, {r['ci_u']:+.1f}]")
    print(f"      p-value: {r['pval']:.4f} {sig}")
    print(f"      N={r['n']}, clusters={r['n_clusters']}")

print("\n  [2] DiD Spring AM vs PM:")
if "did_spring_am" in results and "did_spring_pm" in results:
    ra = results["did_spring_am"]
    rp = results["did_spring_pm"]
    print(f"      AM: {ra['coef']:+.2f} ({ra['pct']:+.1f}%) p={ra['pval']:.4f}")
    print(f"      PM: {rp['coef']:+.2f} ({rp['pct']:+.1f}%) p={rp['pval']:.4f}")

print("\n  [3] Pre-trend test (parallel trends):")
if "pre_trend_test" in results:
    pt = results["pre_trend_test"]
    print(f"      F={pt['F_stat']}, p={pt['p_value']}, df={pt['df']}")
    if pt["p_value"] is not None:
        if pt["p_value"] > 0.10:
            print(f"      PASS: Cannot reject parallel trends (p>{0.10})")
        else:
            print(f"      FAIL: Pre-trends differ (p<0.10)")

print("\n  [4] Fall DST (symmetry check):")
if "did_fall_total" in results:
    r = results["did_fall_total"]
    print(f"      Total: {r['coef']:+.2f} ({r['pct']:+.1f}%) p={r['pval']:.4f}")

print("\n  [5] Robustness summary:")
if "bandwidth_sensitivity" in results:
    signs = [r["coef"] > 0 for r in results["bandwidth_sensitivity"]]
    print(f"      Bandwidth: {sum(signs)}/{len(signs)} positive across bw=[7,10,14,21]")
if "leave_one_out" in results:
    loo = results["leave_one_out"]
    signs = [v["coef"] > 0 for v in loo.values()]
    print(f"      Leave-one-out: {sum(signs)}/{len(signs)} positive")
if "placebo" in results:
    sig_plac = [r for r in results["placebo"] if r["pval"] < 0.10]
    print(f"      Placebo: {len(sig_plac)}/{len(results['placebo'])} significant at 10% "
          f"(should be 0)")

print("\n  [6] Old spec vs new DiD comparison:")
if "old_spec_no_control" in results and "did_spring_total" in results:
    old = results["old_spec_no_control"]
    new = results["did_spring_total"]
    print(f"      Old (3-city, no control): {old['coef']:+.2f} p={old['pval']:.4f}")
    print(f"      New (7-city DiD):         {new['coef']:+.2f} p={new['pval']:.4f}")

print(f"\n{'='*70}")
print("ANALYSIS COMPLETE")
print("=" * 70)
