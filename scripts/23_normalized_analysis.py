"""
Round 5 (Supplement): Normalized Analysis — Robustness to Scale Differences

Motivation: The pre-trend F-test fails (F=3.29, p=0.0004) in the 7-city DiD because
huge scale differences between cities (Tempe ~12.8/day vs NYC ~450/day) create
variance heterogeneity that survives city fixed effects.

This script runs 7 additional analyses to check robustness and recover the
parallel-trends property:

  1. Log Specification        — ln(total+1)
  2. Percentage Deviation     — demeaned within city×event, no scale differences
  3. Within-City Rate         — total / city_mean_total
  4. Weekend-Weekday Triple-D — triple interaction: post × dst_city × is_weekday
  5. Randomization Inference  — permutation test for spring total and AM
  6. Placebo (non-DST Sundays)— 4 fake transition dates
  7. Comparison Table         — old spec vs. each new spec

Output: results/round5_normalized.json
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
import json
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')

BASE_DIR  = Path("/Users/leida/Cline/social_media_paper_3")
DATA_DIR  = BASE_DIR / "data" / "analysis"
RES_DIR   = BASE_DIR / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# LOAD PANEL
# ============================================================
print("=" * 70)
print("LOADING EXPANDED PANEL")
print("=" * 70)

panel = pd.read_csv(DATA_DIR / "expanded_panel.csv", parse_dates=["date"])
print(f"  Rows: {len(panel):,}  Cities: {panel['city'].nunique()}")
print(f"  DST cities: {sorted(panel[panel['dst_city']==1]['city'].unique())}")
print(f"  Control:    {sorted(panel[panel['dst_city']==0]['city'].unique())}")
print(f"  Date range: {panel['date'].min().date()} – {panel['date'].max().date()}")

DST_CITIES = panel[panel["dst_city"] == 1]["city"].unique().tolist()
ALL_CITIES = panel["city"].unique().tolist()

# Ensure city_year column
if "city_year" not in panel.columns:
    panel["city_year"] = panel["city"] + "_" + panel["year"].astype(str)

# is_weekday
panel["is_weekday"] = (panel["dow"].between(0, 4)).astype(int)

results = {}  # master results dict

# ============================================================
# HELPER FUNCTIONS (adapted from script 22)
# ============================================================

def make_fe_dummies(data, col, prefix):
    """Dummy-encode a column, drop first for identification."""
    vals = data[col].astype(str)
    return pd.get_dummies(vals, prefix=prefix, drop_first=True, dtype=float).reset_index(drop=True)


def did_ols(data, y_col, bw=14, extra_cols=None, weather_ctrl=False,
            city_fe=True, year_fe=True, dow_fe=True, cluster_col="city_year"):
    """
    Core DiD OLS helper.
    Returns dict with coef, se, pval, ci_l, ci_u, n, n_clusters, pct, r2.
    extra_cols: list of column names to add to X (must already exist in data).
    """
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    # Drop rows where the dependent variable is NaN (e.g. zero pre-period mean in pct_dev)
    sub = sub.dropna(subset=[y_col]).reset_index(drop=True)
    if len(sub) < 20:
        return None

    if "city_year" not in sub.columns:
        sub["city_year"] = sub["city"] + "_" + sub["year"].astype(str)

    sub["post_x_dst"] = sub["post"] * sub["dst_city"]

    parts = [sub[["post", "post_x_dst"]].reset_index(drop=True)]
    if city_fe:
        parts.append(make_fe_dummies(sub, "city", "c"))
    if year_fe:
        parts.append(make_fe_dummies(sub, "year", "y"))
    if dow_fe:
        parts.append(make_fe_dummies(sub, "dow", "d"))
    if weather_ctrl:
        parts.append(sub[["tmax", "tmin", "precip", "wind_max"]].fillna(0).reset_index(drop=True))
    if extra_cols:
        parts.append(sub[extra_cols].reset_index(drop=True))

    X = sm.add_constant(pd.concat(parts, axis=1))
    y = sub[y_col].values.astype(float)

    groups = sub[cluster_col].values
    n_clusters = len(np.unique(groups))

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': groups})

    ci = model.conf_int().loc["post_x_dst"]
    mean_y_dst = sub[sub["dst_city"] == 1][y_col].mean()
    coef = float(model.params["post_x_dst"])
    pct = coef / mean_y_dst * 100 if mean_y_dst != 0 else 0

    return {
        "coef": coef,
        "se":   float(model.bse["post_x_dst"]),
        "pval": float(model.pvalues["post_x_dst"]),
        "ci_l": float(ci[0]),
        "ci_u": float(ci[1]),
        "n":    len(sub),
        "n_clusters": n_clusters,
        "pct":  round(pct, 2),
        "mean_y_dst": round(float(mean_y_dst), 4),
        "r2":   round(float(model.rsquared), 4),
    }


def event_study_with_pretrend(data, y_col, bw=14, city_fe=True, year_fe=True):
    """Event study DiD; returns (list_of_coefs, pre_trend_dict)."""
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    if len(sub) < 50:
        return None, None

    if "city_year" not in sub.columns:
        sub["city_year"] = sub["city"] + "_" + sub["year"].astype(str)

    days        = sorted(sub["days_from_dst"].unique())
    days_no_ref = [d for d in days if d != -1]

    int_names = []
    day_names = []
    for d in days_no_ref:
        dn, itn = f"day_{d}", f"day_{d}_x_dst"
        sub[dn]  = (sub["days_from_dst"] == d).astype(float)
        sub[itn] = sub[dn] * sub["dst_city"]
        day_names.append(dn)
        int_names.append(itn)

    parts = [sub[int_names].reset_index(drop=True),
             sub[day_names].reset_index(drop=True)]
    if city_fe:
        parts.append(make_fe_dummies(sub, "city", "c"))
    if year_fe:
        parts.append(make_fe_dummies(sub, "year", "y"))

    X = sm.add_constant(pd.concat(parts, axis=1))
    y = sub[y_col].values.astype(float)
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': sub["city_year"].values})

    es = []
    for d in days_no_ref:
        nm = f"day_{d}_x_dst"
        if nm in model.params.index:
            ci = model.conf_int().loc[nm]
            es.append({"day": d, "coef": float(model.params[nm]),
                       "se": float(model.bse[nm]),
                       "pval": float(model.pvalues[nm]),
                       "ci_l": float(ci[0]), "ci_u": float(ci[1])})
    es.append({"day": -1, "coef": 0, "se": 0, "pval": 1, "ci_l": 0, "ci_u": 0})
    es.sort(key=lambda x: x["day"])

    # Pre-trend F-test
    pre_cols = [f"day_{d}_x_dst" for d in days_no_ref if d < -1 and f"day_{d}_x_dst" in model.params.index]
    pre_trend = None
    if len(pre_cols) >= 2:
        try:
            idx_map = {nm: i for i, nm in enumerate(model.params.index)}
            R = np.zeros((len(pre_cols), len(model.params)))
            for i, nm in enumerate(pre_cols):
                R[i, idx_map[nm]] = 1
            f_res = model.f_test(R)
            pre_trend = {"F_stat": round(float(f_res.fvalue), 4),
                         "p_value": round(float(f_res.pvalue), 4),
                         "df": len(pre_cols)}
        except Exception as e:
            pre_trend = {"F_stat": None, "p_value": None, "error": str(e)}

    return es, pre_trend


# ============================================================
# SPLIT PANEL
# ============================================================
spring = panel[panel["is_spring"] == 1].copy()
fall   = panel[panel["is_spring"] == 0].copy()

# ============================================================
# ANALYSIS 1: LOG SPECIFICATION
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 1: LOG SPECIFICATION  ln(total+1)")
print("=" * 70)

panel["log_total"] = np.log(panel["total"] + 1)
panel["log_am"]    = np.log(panel["am"]    + 1)
panel["log_pm"]    = np.log(panel["pm"]    + 1)

spring2 = panel[panel["is_spring"] == 1].copy()
fall2   = panel[panel["is_spring"] == 0].copy()

log_results = {}
for label, col, key in [
    ("Spring log_total", "log_total", "spring_total"),
    ("Spring log_am",    "log_am",    "spring_am"),
    ("Spring log_pm",    "log_pm",    "spring_pm"),
    ("Fall   log_total", "log_total", "fall_total"),
]:
    data_sub = spring2 if "Spring" in label else fall2
    r = did_ols(data_sub, col, bw=14)
    if r:
        pct_str = f"+{r['coef']*100:.1f}%" if r['coef'] > 0 else f"{r['coef']*100:.1f}%"
        sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
        print(f"  {label}: coef={r['coef']:+.4f} (~{pct_str} change) "
              f"p={r['pval']:.4f} {sig}  n={r['n']}")
        log_results[key] = r

# Event study with log
print("\n  Log event study (spring total) + pre-trend F-test...")
es_log, pt_log = event_study_with_pretrend(spring2, "log_total", bw=14)
if pt_log:
    status = "PASS" if (pt_log["p_value"] is not None and pt_log["p_value"] > 0.10) else "FAIL"
    print(f"  Pre-trend F: F={pt_log['F_stat']}, p={pt_log['p_value']}  [{status}]")
log_results["event_study_spring"] = es_log
log_results["pre_trend_spring"]   = pt_log

results["log_spec"] = log_results

# ============================================================
# ANALYSIS 2: PERCENTAGE DEVIATION FROM CITY×EVENT PRE-PERIOD MEAN
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 2: PERCENTAGE DEVIATION FROM CITY×EVENT PRE-MEAN")
print("=" * 70)

def add_pct_deviations(df, value_cols_out):
    """
    For each (city, year, is_spring) cell, compute pre-period mean (post==0) and
    pct deviation for multiple columns in one pass.
    Rows where the pre-period mean is zero or NaN are dropped (avoid div-by-zero).
    value_cols_out: list of (value_col, out_col) tuples.
    """
    df = df.copy()
    df["_ce_key"] = df["city"] + "_" + df["year"].astype(str) + "_" + df["is_spring"].astype(str)
    pre_df = df[df["post"] == 0]
    for value_col, out_col in value_cols_out:
        pm_col = f"_pm_{out_col}"
        pre_means = (pre_df.groupby("_ce_key")[value_col]
                     .mean()
                     .rename(pm_col))
        df = df.merge(pre_means, on="_ce_key", how="left")
        # Replace zero pre-means with NaN so division is NaN, not inf
        df[pm_col] = df[pm_col].replace(0, np.nan)
        df[out_col] = (df[value_col] - df[pm_col]) / df[pm_col] * 100
        df.drop(columns=[pm_col], inplace=True)
    df.drop(columns=["_ce_key"], inplace=True)
    return df

panel_pct = add_pct_deviations(
    panel,
    [("total", "pct_dev"), ("am", "pct_dev_am"), ("pm", "pct_dev_pm")]
)

spring_pct = panel_pct[panel_pct["is_spring"] == 1].copy()
fall_pct   = panel_pct[panel_pct["is_spring"] == 0].copy()

pct_results = {}
for label, df_sub, col, key in [
    ("Spring pct_dev",    spring_pct, "pct_dev",    "spring_total"),
    ("Spring pct_dev_am", spring_pct, "pct_dev_am", "spring_am"),
    ("Spring pct_dev_pm", spring_pct, "pct_dev_pm", "spring_pm"),
    ("Fall   pct_dev",    fall_pct,   "pct_dev",    "fall_total"),
]:
    # No city FE (already demeaned); keep year_FE + dow_FE
    r = did_ols(df_sub, col, bw=14, city_fe=False)
    if r:
        sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
        print(f"  {label}: coef={r['coef']:+.2f}pp p={r['pval']:.4f} {sig}  n={r['n']}")
        pct_results[key] = r

# Pre-trend F
es_pct, pt_pct = event_study_with_pretrend(spring_pct, "pct_dev", bw=14, city_fe=False)
if pt_pct:
    status = "PASS" if (pt_pct["p_value"] is not None and pt_pct["p_value"] > 0.10) else "FAIL"
    print(f"\n  Pre-trend F (pct_dev): F={pt_pct['F_stat']}, p={pt_pct['p_value']}  [{status}]")
pct_results["event_study_spring"] = es_pct
pct_results["pre_trend_spring"]   = pt_pct

results["pct_deviation"] = pct_results

# ============================================================
# ANALYSIS 3: WITHIN-CITY RATE
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 3: WITHIN-CITY RATE  (total / city_mean_total)")
print("=" * 70)

city_means = panel.groupby("city")["total"].mean().rename("city_mean")
panel_rate = panel.merge(city_means, on="city", how="left")
panel_rate["crash_rate"]    = panel_rate["total"] / panel_rate["city_mean"]
panel_rate["crash_rate_am"] = panel_rate["am"]    / panel_rate.groupby("city")["am"].transform("mean")
panel_rate["crash_rate_pm"] = panel_rate["pm"]    / panel_rate.groupby("city")["pm"].transform("mean")

spring_rate = panel_rate[panel_rate["is_spring"] == 1].copy()
fall_rate   = panel_rate[panel_rate["is_spring"] == 0].copy()

rate_results = {}
for label, df_sub, col, key in [
    ("Spring crash_rate",    spring_rate, "crash_rate",    "spring_total"),
    ("Spring crash_rate_am", spring_rate, "crash_rate_am", "spring_am"),
    ("Spring crash_rate_pm", spring_rate, "crash_rate_pm", "spring_pm"),
    ("Fall   crash_rate",    fall_rate,   "crash_rate",    "fall_total"),
]:
    r = did_ols(df_sub, col, bw=14)
    if r:
        sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
        print(f"  {label}: coef={r['coef']:+.4f} p={r['pval']:.4f} {sig}  n={r['n']}")
        rate_results[key] = r

es_rate, pt_rate = event_study_with_pretrend(spring_rate, "crash_rate", bw=14)
if pt_rate:
    status = "PASS" if (pt_rate["p_value"] is not None and pt_rate["p_value"] > 0.10) else "FAIL"
    print(f"\n  Pre-trend F (crash_rate): F={pt_rate['F_stat']}, p={pt_rate['p_value']}  [{status}]")
rate_results["event_study_spring"] = es_rate
rate_results["pre_trend_spring"]   = pt_rate

results["within_city_rate"] = rate_results

# ============================================================
# ANALYSIS 4: WEEKEND–WEEKDAY TRIPLE DIFFERENCE
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 4: WEEKEND–WEEKDAY TRIPLE DIFFERENCE")
print("=" * 70)
print("  Theory: DST sleep deprivation → weekday commuters, not weekend drivers")

def triple_diff(data, y_col, bw=14):
    """
    total ~ post × dst_city × is_weekday (+ all lower-order) + city_FE + year_FE
    Returns dict with all three two-way interactions and the triple.
    """
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    if len(sub) < 20:
        return None

    if "city_year" not in sub.columns:
        sub["city_year"] = sub["city"] + "_" + sub["year"].astype(str)

    sub["post_x_dst"]      = sub["post"]     * sub["dst_city"]
    sub["post_x_wkd"]      = sub["post"]     * sub["is_weekday"]
    sub["dst_x_wkd"]       = sub["dst_city"] * sub["is_weekday"]
    sub["triple"]          = sub["post"]     * sub["dst_city"] * sub["is_weekday"]

    parts = [sub[["post", "is_weekday", "post_x_dst",
                   "post_x_wkd", "dst_x_wkd", "triple"]].reset_index(drop=True),
             make_fe_dummies(sub, "city", "c"),
             make_fe_dummies(sub, "year", "y")]
    X = sm.add_constant(pd.concat(parts, axis=1))
    y = sub[y_col].values.astype(float)
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': sub["city_year"].values})

    out = {}
    for nm in ["post", "post_x_dst", "post_x_wkd", "dst_x_wkd", "triple"]:
        if nm in model.params.index:
            ci = model.conf_int().loc[nm]
            out[nm] = {"coef": float(model.params[nm]),
                       "se":   float(model.bse[nm]),
                       "pval": float(model.pvalues[nm]),
                       "ci_l": float(ci[0]), "ci_u": float(ci[1])}
    out["n"] = len(sub)
    out["n_clusters"] = len(np.unique(sub["city_year"].values))
    out["r2"] = round(float(model.rsquared), 4)
    return out

triple_spring = {}
for label, col, key in [
    ("Spring total", "total", "spring_total"),
    ("Spring am",    "am",    "spring_am"),
    ("Fall total",   "total", "fall_total"),
]:
    df_sub = spring if "Spring" in label else fall
    r = triple_diff(df_sub, col, bw=14)
    if r:
        t = r["triple"]
        sig = "***" if t["pval"]<0.01 else "**" if t["pval"]<0.05 else "*" if t["pval"]<0.10 else ""
        print(f"  {label}:")
        print(f"    post×dst_city:              coef={r['post_x_dst']['coef']:+8.3f} p={r['post_x_dst']['pval']:.4f}")
        print(f"    post×is_weekday:            coef={r['post_x_wkd']['coef']:+8.3f} p={r['post_x_wkd']['pval']:.4f}")
        print(f"    TRIPLE (post×dst×weekday):  coef={t['coef']:+8.3f} p={t['pval']:.4f} {sig}")
        triple_spring[key] = r

results["triple_diff"] = triple_spring

# ============================================================
# ANALYSIS 5: RANDOMIZATION INFERENCE (1000 permutations)
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 5: RANDOMIZATION INFERENCE (1000 permutations)")
print("=" * 70)
print("  Permuting dst_city label across cities within each permutation...")

rng = np.random.default_rng(seed=42)

def perm_did(data, y_col, bw=14, n_perm=1000):
    """
    Randomly reassign dst_city label (city-level), run DiD, collect distribution.
    Returns real_coef, perm_coefs, ri_pval.
    """
    sub = data[abs(data["days_from_dst"]) <= bw].copy().reset_index(drop=True)
    cities = sub["city"].unique()
    n_dst  = int(sub.groupby("city")["dst_city"].first().sum())  # preserve # of DST cities

    # Real coefficient
    real_r = did_ols(data, y_col, bw=bw)
    if real_r is None:
        return None
    real_coef = real_r["coef"]

    # Permutation loop
    perm_coefs = []
    for _ in range(n_perm):
        perm_dst_cities = rng.choice(cities, size=n_dst, replace=False)
        sub_p = sub.copy()
        sub_p["dst_city"] = sub_p["city"].isin(perm_dst_cities).astype(int)
        sub_p["post_x_dst"] = sub_p["post"] * sub_p["dst_city"]

        # Ensure at least 2 values in dst_city after permutation
        if sub_p["dst_city"].nunique() < 2:
            continue

        parts = [sub_p[["post", "post_x_dst"]].reset_index(drop=True),
                 make_fe_dummies(sub_p, "city", "c"),
                 make_fe_dummies(sub_p, "year", "y"),
                 make_fe_dummies(sub_p, "dow", "d")]
        X = sm.add_constant(pd.concat(parts, axis=1))
        y = sub_p[y_col].values.astype(float)
        try:
            m = sm.OLS(y, X).fit()
            if "post_x_dst" in m.params:
                perm_coefs.append(float(m.params["post_x_dst"]))
        except Exception:
            pass

    if len(perm_coefs) == 0:
        return None

    perm_arr  = np.array(perm_coefs)
    ri_pval   = np.mean(np.abs(perm_arr) >= np.abs(real_coef))
    return {
        "real_coef":    round(real_coef, 4),
        "perm_mean":    round(float(np.mean(perm_arr)), 4),
        "perm_std":     round(float(np.std(perm_arr)), 4),
        "perm_p5":      round(float(np.percentile(perm_arr, 5)), 4),
        "perm_p95":     round(float(np.percentile(perm_arr, 95)), 4),
        "ri_pval":      round(float(ri_pval), 4),
        "n_perm":       len(perm_coefs),
    }

ri_results = {}
for label, df_sub, col, key in [
    ("Spring total", spring, "total", "spring_total"),
    ("Spring am",    spring, "am",    "spring_am"),
]:
    print(f"\n  Running {label} (1000 perms)...", end=" ", flush=True)
    r = perm_did(df_sub, col, bw=14, n_perm=1000)
    if r:
        print(f"done.  real={r['real_coef']:+.3f}, RI p={r['ri_pval']:.4f}")
        ri_results[key] = r
    else:
        print("failed.")

results["randomization_inference"] = ri_results

# ============================================================
# ANALYSIS 6: PLACEBO — NON-DST SUNDAYS AS FAKE TRANSITION DATES
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 6: PLACEBO WITH NON-DST SUNDAYS")
print("=" * 70)

import calendar
from datetime import datetime, timedelta

def get_nth_sunday_of_month(year, month, n=1):
    """Return the n-th Sunday (1-indexed) of the given month/year."""
    cal = calendar.monthcalendar(year, month)
    sundays = [week[6] for week in cal if week[6] != 0]
    if n <= len(sundays):
        return datetime(year, month, sundays[n-1])
    return None

# Build a FULL daily city-level lookup by re-reading raw crash files.
# The expanded_panel only covers ±21 days around DST events, so placebo dates
# in May/June/July/August are absent from it.
print("  Building full daily lookup from raw crash files...")

def _load_full_daily():
    import calendar as _cal
    CRASH_DIR = BASE_DIR / "data" / "crashes"
    frames = []

    # NYC
    df = pd.read_csv(CRASH_DIR / "nyc_crashes.csv", low_memory=False,
                     usecols=["crash_date", "crash_time"])
    df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
    df["hour"] = pd.to_numeric(df["crash_time"].str.split(":").str[0], errors="coerce")
    df["city"] = "nyc"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # Chicago
    df = pd.read_csv(CRASH_DIR / "chicago_crashes.csv", low_memory=False,
                     usecols=["crash_date", "crash_hour"])
    df["date"] = pd.to_datetime(df["crash_date"], errors="coerce").dt.normalize()
    df["hour"] = pd.to_numeric(df["crash_hour"], errors="coerce")
    df["city"] = "chicago"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # LA
    df = pd.read_csv(CRASH_DIR / "la_crashes.csv", low_memory=False)
    df["date"] = pd.to_datetime(df["date_occ"], errors="coerce").dt.normalize()
    df["hour"] = pd.to_numeric(df["time_occ"].astype(str).str.zfill(4).str[:2], errors="coerce")
    df["city"] = "losangeles"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # Tempe
    df = pd.read_csv(CRASH_DIR / "tempe_crashes.csv", low_memory=False)
    df["datetime"] = pd.to_datetime(df["DateTime"], unit="ms", errors="coerce")
    df["date"] = df["datetime"].dt.normalize()
    df["hour"] = df["datetime"].dt.hour
    df["city"] = "tempe"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # Seattle
    df = pd.read_csv(CRASH_DIR / "seattle_crashes.csv", low_memory=False)
    df["datetime"] = pd.to_datetime(df["INCDTTM"], errors="coerce")
    df["date"] = df["datetime"].dt.normalize()
    df["hour"] = df["datetime"].dt.hour
    df["city"] = "seattle"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # Boston
    df = pd.read_csv(CRASH_DIR / "boston_crashes.csv", low_memory=False)
    df["datetime"] = pd.to_datetime(df["dispatch_ts"], errors="coerce", utc=True).dt.tz_convert(None)
    df["date"] = df["datetime"].dt.normalize()
    df["hour"] = df["datetime"].dt.hour
    df["city"] = "boston"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    # Denver
    df = pd.read_csv(CRASH_DIR / "denver_crashes.csv", low_memory=False)
    df["datetime"] = pd.to_datetime(df["first_occurrence_date"], unit="ms", errors="coerce")
    df["date"] = df["datetime"].dt.normalize()
    df["hour"] = df["datetime"].dt.hour
    df["city"] = "denver"
    frames.append(df[["date", "hour", "city"]].dropna(subset=["date"]))

    raw = pd.concat(frames, ignore_index=True)
    daily = raw.groupby(["date", "city"]).agg(total=("hour", "count")).reset_index()
    am_counts = (raw[(raw["hour"] >= 6) & (raw["hour"] < 10)]
                 .groupby(["date", "city"]).size().reset_index(name="am"))
    pm_counts = (raw[(raw["hour"] >= 16) & (raw["hour"] < 19)]
                 .groupby(["date", "city"]).size().reset_index(name="pm"))
    daily = daily.merge(am_counts, on=["date", "city"], how="left")
    daily = daily.merge(pm_counts, on=["date", "city"], how="left")
    daily["am"] = daily["am"].fillna(0).astype(int)
    daily["pm"] = daily["pm"].fillna(0).astype(int)
    return daily

daily_lookup = _load_full_daily()
print(f"  Full daily lookup: {len(daily_lookup):,} city-day rows, "
      f"{daily_lookup['date'].min().date()} – {daily_lookup['date'].max().date()}")

def build_placebo_panel(fake_dst_fn, years=None):
    """
    fake_dst_fn: callable(year) -> datetime | None, returns fake DST date for that year.
    Returns a panel-like DataFrame around those fake dates.
    """
    if years is None:
        years = range(2012, 2026)
    rows = []
    for year in years:
        fake_date = fake_dst_fn(year)
        if fake_date is None:
            continue
        for delta in range(-14, 15):
            d = pd.Timestamp(fake_date + timedelta(days=delta))
            for city in ALL_CITIES:
                match = daily_lookup[(daily_lookup["date"] == d) & (daily_lookup["city"] == city)]
                if len(match) == 0:
                    continue
                row = match.iloc[0]
                rows.append({
                    "date":         d,
                    "city":         city,
                    "days_from_dst": delta,
                    "post":         1 if delta > 0 else 0,
                    "dst_city":     1 if city in DST_CITIES else 0,
                    "dow":          d.weekday(),
                    "year":         year,
                    "city_year":    city + "_" + str(year),
                    "total":        int(row["total"]),
                    "am":           int(row["am"]),
                    "pm":           int(row["pm"]),
                })
    return pd.DataFrame(rows)

# 4 Placebo dates: 1st Sunday of May, 2nd Sunday of June, 1st Sunday of August, 3rd Sunday of July
placebo_specs = [
    ("1st Sunday of May",    lambda y: get_nth_sunday_of_month(y, 5, 1)),
    ("2nd Sunday of June",   lambda y: get_nth_sunday_of_month(y, 6, 2)),
    ("1st Sunday of August", lambda y: get_nth_sunday_of_month(y, 8, 1)),
    ("3rd Sunday of July",   lambda y: get_nth_sunday_of_month(y, 7, 3)),
]

placebo_results = {}
for label, fn in placebo_specs:
    pb = build_placebo_panel(fn)
    if len(pb) < 50:
        print(f"  {label}: too few observations, skipped.")
        continue
    r = did_ols(pb, "total", bw=14)
    if r:
        sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
        null_str = "NULL ✓" if r["pval"] >= 0.10 else f"SIGNIFICANT {sig} ✗"
        print(f"  {label}: coef={r['coef']:+.2f} p={r['pval']:.4f}  [{null_str}]")
        placebo_results[label] = r

results["placebo_nondst_sundays"] = placebo_results

# ============================================================
# ANALYSIS 7: COMPARISON TABLE
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS 7: COMPARISON TABLE")
print("=" * 70)

# Pull from already-computed results and from round5_expanded_did.json
prev_file = RES_DIR / "round5_expanded_did.json"
prev = {}
if prev_file.exists():
    with open(prev_file) as f:
        prev = json.load(f)

def fmt_row(label, coef, pct, pval, note=""):
    sig = "***" if pval < 0.01 else "**" if pval < 0.05 else "*" if pval < 0.10 else "n.s."
    return {"spec": label, "coef": round(coef, 3), "pct": round(pct, 2),
            "pval": round(pval, 4), "sig": sig, "note": note}

comparison = {}

# --- Spring total ---
rows_spring_total = []
if "old_spec_no_control" in prev:
    o = prev["old_spec_no_control"]
    rows_spring_total.append(fmt_row("Old (3-city, no control)", o["coef"], o["pct"], o["pval"],
                                     "post=days1-5, city×year FE"))
if "did_spring_total" in prev:
    o = prev["did_spring_total"]
    rows_spring_total.append(fmt_row("New DiD (7-city, control)", o["coef"], o["pct"], o["pval"],
                                     "post×dst_city, bw=14"))
if "did_spring_weather" in prev:
    o = prev["did_spring_weather"]
    rows_spring_total.append(fmt_row("New DiD + weather", o["coef"], o["pct"], o["pval"],
                                     "post×dst_city + tmax/tmin/precip/wind"))
if "log_spec" in results and "spring_total" in results["log_spec"]:
    o = results["log_spec"]["spring_total"]
    rows_spring_total.append(fmt_row("Log spec (7-city DiD)", o["coef"], o["coef"]*100, o["pval"],
                                     "ln(total+1), coef≈% change"))
if "pct_deviation" in results and "spring_total" in results["pct_deviation"]:
    o = results["pct_deviation"]["spring_total"]
    rows_spring_total.append(fmt_row("Pct deviation (demeaned)", o["coef"], o["coef"], o["pval"],
                                     "pp change vs city-event pre-mean"))
if "within_city_rate" in results and "spring_total" in results["within_city_rate"]:
    o = results["within_city_rate"]["spring_total"]
    rows_spring_total.append(fmt_row("Within-city rate", o["coef"], o["coef"]*100, o["pval"],
                                     "total/city_mean, coef≈% change"))

comparison["spring_total"] = rows_spring_total

# --- Spring AM ---
rows_spring_am = []
if "did_spring_am" in prev:
    o = prev["did_spring_am"]
    rows_spring_am.append(fmt_row("New DiD (7-city, control)", o["coef"], o["pct"], o["pval"], "AM crashes"))
if "log_spec" in results and "spring_am" in results["log_spec"]:
    o = results["log_spec"]["spring_am"]
    rows_spring_am.append(fmt_row("Log spec", o["coef"], o["coef"]*100, o["pval"], "ln(am+1)"))
if "pct_deviation" in results and "spring_am" in results["pct_deviation"]:
    o = results["pct_deviation"]["spring_am"]
    rows_spring_am.append(fmt_row("Pct deviation", o["coef"], o["coef"], o["pval"], "pp"))
comparison["spring_am"] = rows_spring_am

# --- Spring PM ---
rows_spring_pm = []
if "did_spring_pm" in prev:
    o = prev["did_spring_pm"]
    rows_spring_pm.append(fmt_row("New DiD (7-city, control)", o["coef"], o["pct"], o["pval"], "PM crashes"))
if "log_spec" in results and "spring_pm" in results["log_spec"]:
    o = results["log_spec"]["spring_pm"]
    rows_spring_pm.append(fmt_row("Log spec", o["coef"], o["coef"]*100, o["pval"], "ln(pm+1)"))
comparison["spring_pm"] = rows_spring_pm

# --- Fall total ---
rows_fall_total = []
if "did_fall_total" in prev:
    o = prev["did_fall_total"]
    rows_fall_total.append(fmt_row("New DiD (7-city, control)", o["coef"], o["pct"], o["pval"], "fall DST"))
if "log_spec" in results and "fall_total" in results["log_spec"]:
    o = results["log_spec"]["fall_total"]
    rows_fall_total.append(fmt_row("Log spec", o["coef"], o["coef"]*100, o["pval"], "ln(total+1)"))
comparison["fall_total"] = rows_fall_total

results["comparison_table"] = comparison

# Print comparison table
for outcome, rows in comparison.items():
    print(f"\n  ── {outcome.upper()} ──")
    for r in rows:
        print(f"  {r['spec']:42s}  coef={r['coef']:+8.3f}  %={r['pct']:+6.2f}  "
              f"p={r['pval']:.4f} {r['sig']:4s}  [{r['note']}]")

# ============================================================
# SAVE RESULTS
# ============================================================
print(f"\n{'='*70}")
print("SAVING RESULTS → results/round5_normalized.json")
print("=" * 70)

with open(RES_DIR / "round5_normalized.json", "w") as f:
    json.dump(results, f, indent=2, default=str)
print(f"  Saved: {RES_DIR / 'round5_normalized.json'}")

# ============================================================
# FINAL SUMMARY
# ============================================================
print(f"\n{'='*70}")
print("FINAL SUMMARY")
print("=" * 70)

print("\n  ┌─ Pre-trend F-test by specification ─────────────────────────────┐")
for spec_label, pt in [
    ("Raw levels (from script 22)", prev.get("pre_trend_test")),
    ("Log spec",                    results.get("log_spec", {}).get("pre_trend_spring")),
    ("Pct deviation",               results.get("pct_deviation", {}).get("pre_trend_spring")),
    ("Within-city rate",            results.get("within_city_rate", {}).get("pre_trend_spring")),
]:
    if pt and pt.get("F_stat") is not None:
        status = "PASS ✓" if pt["p_value"] > 0.10 else "FAIL ✗"
        print(f"  │  {spec_label:35s}  F={pt['F_stat']:6.3f}  p={pt['p_value']:.4f}  {status}")
    else:
        print(f"  │  {spec_label:35s}  (not available)")
print("  └──────────────────────────────────────────────────────────────────┘")

print("\n  ┌─ Main DiD coefficient across specs (spring total) ──────────────┐")
for spec_label, key1, key2 in [
    ("Raw levels DiD",   "did_spring_total", None),
    ("Log spec DiD",     None, ("log_spec", "spring_total")),
    ("Pct deviation DiD",None, ("pct_deviation", "spring_total")),
    ("Rate DiD",         None, ("within_city_rate", "spring_total")),
]:
    if key1 and key1 in prev:
        r = prev[key1]
    elif key2 and key2[0] in results and key2[1] in results[key2[0]]:
        r = results[key2[0]][key2[1]]
    else:
        r = None
    if r:
        sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else "n.s."
        print(f"  │  {spec_label:35s}  coef={r['coef']:+8.4f}  p={r['pval']:.4f}  {sig}")
print("  └──────────────────────────────────────────────────────────────────┘")

print("\n  ┌─ Randomization Inference ────────────────────────────────────────┐")
for key, label in [("spring_total", "Spring total"), ("spring_am", "Spring AM")]:
    r = results.get("randomization_inference", {}).get(key)
    if r:
        print(f"  │  {label:20s}  real={r['real_coef']:+.3f}  "
              f"perm sd={r['perm_std']:.3f}  RI-p={r['ri_pval']:.4f}")
print("  └──────────────────────────────────────────────────────────────────┘")

print("\n  ┌─ Placebo (non-DST Sundays) ──────────────────────────────────────┐")
for label, r in results.get("placebo_nondst_sundays", {}).items():
    status = "NULL ✓" if r["pval"] >= 0.10 else "SIG ✗"
    print(f"  │  {label:30s}  coef={r['coef']:+.2f}  p={r['pval']:.4f}  [{status}]")
print("  └──────────────────────────────────────────────────────────────────┘")

print("\n  ┌─ Triple DiD (post × dst_city × is_weekday) ─────────────────────┐")
for key, label in [("spring_total", "Spring total"), ("spring_am", "Spring AM")]:
    r = results.get("triple_diff", {}).get(key)
    if r and "triple" in r:
        t = r["triple"]
        sig = "***" if t["pval"]<0.01 else "**" if t["pval"]<0.05 else "*" if t["pval"]<0.10 else "n.s."
        print(f"  │  {label:20s}  triple coef={t['coef']:+.3f}  p={t['pval']:.4f}  {sig}")
print("  └──────────────────────────────────────────────────────────────────┘")

print(f"\n{'='*70}")
print("ANALYSIS COMPLETE")
print("=" * 70)
