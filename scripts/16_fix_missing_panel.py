"""
Round 4 Fix: Correct missing-value handling in 3-city DST panel.

CRITICAL FIX (identified by reviewer):
  The original 10_round3_analysis.py filled missing city-day observations with
  zero crashes (when len(dd)==0, treated as 0 accidents). This inflated the panel
  from 732 real observations to 840 in the spring bw=14 specification.

  Missing data is systematic — concentrated at data coverage edges:
    - Chicago 2012-2015 (data starts 2013-03-03): 206 missing obs
    - LA 2025 (data ends 2025-03-08): 45 missing obs
    - NYC 2012 (data starts 2012-07-01): 30 missing obs

  This script drops those missing city-days instead of zero-filling them,
  then re-runs all main regressions with identical specifications.

Output:
  - results/round4_fixed_panel.json: all regression results
  - results/panel_coverage.csv: observation counts per city-year
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.preprocessing import LabelEncoder
import json
import calendar
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ========== LOAD ALL 3 CITIES ==========
print("Loading crash data (3 cities)...")

nyc = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_time"])
nyc["date"] = pd.to_datetime(nyc["crash_date"], errors="coerce").dt.normalize()
nyc["hour"] = pd.to_numeric(nyc["crash_time"].str.split(":").str[0], errors="coerce")
nyc = nyc.dropna(subset=["date"])
nyc["city"] = "nyc"
print(f"  NYC: {len(nyc):,} records, {nyc['date'].min().date()} - {nyc['date'].max().date()}")

chi = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_hour"])
chi["date"] = pd.to_datetime(chi["crash_date"], errors="coerce").dt.normalize()
chi["hour"] = pd.to_numeric(chi["crash_hour"], errors="coerce")
chi = chi.dropna(subset=["date"])
chi["city"] = "chicago"
print(f"  Chicago: {len(chi):,} records, {chi['date'].min().date()} - {chi['date'].max().date()}")

la = pd.read_csv(BASE_DIR / "data/crashes/la_crashes.csv", low_memory=False)
la["date"] = pd.to_datetime(la["date_occ"], errors="coerce").dt.normalize()
la["hour"] = pd.to_numeric(la["time_occ"].astype(str).str[:2], errors="coerce")
la = la.dropna(subset=["date"])
la["city"] = "losangeles"
print(f"  LA: {len(la):,} records, {la['date'].min().date()} - {la['date'].max().date()}")

raw = pd.concat([nyc[["date", "hour", "city"]],
                 chi[["date", "hour", "city"]],
                 la[["date", "hour", "city"]]])
print(f"  Total raw records: {len(raw):,}")

# Aggregate to city-day
daily = raw.groupby(["date", "city"]).agg(total=("hour", "count")).reset_index()
am = raw[(raw["hour"] >= 6) & (raw["hour"] < 10)].groupby(["date", "city"]).size().reset_index(name="am")
pm = raw[(raw["hour"] >= 16) & (raw["hour"] < 19)].groupby(["date", "city"]).size().reset_index(name="pm")
daily = daily.merge(am, on=["date", "city"], how="left").merge(pm, on=["date", "city"], how="left")
daily["am"] = daily["am"].fillna(0).astype(int)
daily["pm"] = daily["pm"].fillna(0).astype(int)

# DST dates
def get_dst():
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

# ========== BUILD PANEL (DROP MISSING, DO NOT ZERO-FILL) ==========
print("\nBuilding corrected panel (dropping missing city-days)...")

rows = []
n_expected = 0
n_missing = 0
missing_log = []

for ev in get_dst():
    for delta in range(-21, 22):
        d = ev["date"] + timedelta(days=delta)
        for city in ["nyc", "chicago", "losangeles"]:
            n_expected += 1
            dd = daily[(daily["date"] == pd.Timestamp(d)) & (daily["city"] == city)]
            if len(dd) == 0:
                n_missing += 1
                missing_log.append({
                    "city": city,
                    "year": ev["year"],
                    "dst_type": ev["type"],
                    "date": pd.Timestamp(d),
                    "dow": d.weekday(),
                    "delta": delta
                })
                continue  # KEY FIX: skip instead of zero-fill
            row = dd.iloc[0]
            rows.append({
                "date": d,
                "city": city,
                "dst_type": ev["type"],
                "dst_year": ev["year"],
                "days_from_dst": delta,
                "post_dst": 1 if delta >= 0 else 0,
                "dow": d.weekday(),
                "is_weekend": 1 if d.weekday() >= 5 else 0,
                "total": int(row["total"]),
                "am": int(row["am"]),
                "pm": int(row["pm"]),
            })

panel = pd.DataFrame(rows)
panel["city_year"] = panel["city"] + "_" + panel["dst_year"].astype(str)

print(f"  Expected obs (all days, bw=21): {n_expected:,}")
print(f"  Actual obs (data available):    {len(panel):,}")
print(f"  Missing (dropped):              {n_missing:,}")
print(f"  Missing rate: {n_missing/n_expected*100:.1f}%")

# Weather
weather = pd.concat([pd.read_csv(BASE_DIR / f"data/weather/{c}_weather.csv")
                      for c in ["nyc", "chicago", "losangeles"]])
weather["date"] = pd.to_datetime(weather["date"])
wp = weather.groupby("date").agg(tmax=("tmax", "mean"), precip=("precip", "mean")).reset_index()
panel = panel.merge(wp, on="date", how="left")

spring = panel[panel["dst_type"] == "spring"].copy()
fall = panel[panel["dst_type"] == "fall"].copy()

# ========== PANEL COVERAGE TABLE ==========
print("\nGenerating panel coverage table...")
coverage_rows = []
for city in ["nyc", "chicago", "losangeles"]:
    city_daily = daily[daily["city"] == city]
    city_dates = set(city_daily["date"])
    for year in range(2012, 2026):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6] != 0]
        spring_dst = datetime(year, 3, sundays[1])
        nov_cal = calendar.monthcalendar(year, 11)
        sundays_n = [w[6] for w in nov_cal if w[6] != 0]
        fall_dst = datetime(year, 11, sundays_n[0])

        # Count weekdays within bw=14 for each season
        for season, dst_date in [("spring", spring_dst), ("fall", fall_dst)]:
            n_weekdays = 0
            n_with_data = 0
            for delta in range(-14, 15):
                d = dst_date + timedelta(days=delta)
                if d.weekday() >= 5:
                    continue
                n_weekdays += 1
                if pd.Timestamp(d) in city_dates:
                    n_with_data += 1
            coverage_rows.append({
                "city": city,
                "year": year,
                "season": season,
                "expected_weekdays_bw14": n_weekdays,
                "observed_days": n_with_data,
                "coverage_pct": round(n_with_data / n_weekdays * 100, 1) if n_weekdays > 0 else 0
            })

coverage_df = pd.DataFrame(coverage_rows)
coverage_df.to_csv(RESULTS_DIR / "panel_coverage.csv", index=False)
print(f"  Coverage table saved to {RESULTS_DIR / 'panel_coverage.csv'}")

# Summary of coverage
print("\n  Coverage summary (bw=14, weekdays):")
for city in ["nyc", "chicago", "losangeles"]:
    city_cov = coverage_df[coverage_df["city"] == city]
    fully_covered = city_cov[city_cov["coverage_pct"] == 100.0]
    partial = city_cov[(city_cov["coverage_pct"] > 0) & (city_cov["coverage_pct"] < 100.0)]
    no_data = city_cov[city_cov["coverage_pct"] == 0.0]
    print(f"    {city}: {len(fully_covered)} full, {len(partial)} partial, {len(no_data)} no data")

results = {}

# ========== REGRESSION FUNCTIONS ==========
def did_cluster(data, y_col, bw=14, weather_ctrl=False):
    """DiD regression with city*year FE + DOW FE, city*year clustered SEs."""
    sub = data[(data["is_weekend"] == 0) & (abs(data["days_from_dst"]) <= bw)].copy()
    sub["post"] = ((sub["days_from_dst"] >= 1) & (sub["days_from_dst"] <= 5)).astype(float)
    le = LabelEncoder()
    sub["fe"] = le.fit_transform(sub["city_year"])
    parts = [sub[["post"]].reset_index(drop=True),
             pd.get_dummies(sub["dow"], prefix="d", drop_first=True, dtype=float).reset_index(drop=True),
             pd.get_dummies(sub["fe"], prefix="f", drop_first=True, dtype=float).reset_index(drop=True)]
    if weather_ctrl:
        parts.append(sub[["tmax", "precip"]].fillna(0).reset_index(drop=True))
    X = sm.add_constant(pd.concat(parts, axis=1))
    model = sm.OLS(sub[y_col].values, X).fit(cov_type='cluster', cov_kwds={'groups': sub["city_year"].values})
    ci = model.conf_int().loc["post"]
    return {"coef": float(model.params["post"]), "se": float(model.bse["post"]),
            "pval": float(model.pvalues["post"]), "ci_l": float(ci[0]), "ci_u": float(ci[1]),
            "n": len(sub), "k": len(np.unique(sub["city_year"]))}


def poisson_did(data, y_col, bw=14):
    """Poisson regression with city*year FE + DOW FE."""
    sub = data[(data["is_weekend"] == 0) & (abs(data["days_from_dst"]) <= bw)].copy()
    sub["post"] = ((sub["days_from_dst"] >= 1) & (sub["days_from_dst"] <= 5)).astype(float)
    le = LabelEncoder()
    sub["fe"] = le.fit_transform(sub["city_year"])
    parts = [sub[["post"]].reset_index(drop=True),
             pd.get_dummies(sub["dow"], prefix="d", drop_first=True, dtype=float).reset_index(drop=True),
             pd.get_dummies(sub["fe"], prefix="f", drop_first=True, dtype=float).reset_index(drop=True)]
    X = sm.add_constant(pd.concat(parts, axis=1))
    try:
        model = sm.Poisson(sub[y_col].values, X).fit(disp=0, maxiter=100)
        # Robust SEs
        model_robust = sm.Poisson(sub[y_col].values, X).fit(disp=0, maxiter=100, cov_type='HC1')
        ci = model_robust.conf_int().loc["post"]
        return {"coef": float(model_robust.params["post"]),
                "se": float(model_robust.bse["post"]),
                "pval": float(model_robust.pvalues["post"]),
                "ci_l": float(ci[0]), "ci_u": float(ci[1]),
                "n": len(sub), "k": len(np.unique(sub["city_year"])),
                "method": "poisson"}
    except Exception as e:
        print(f"  WARNING: Poisson failed for {y_col}: {e}")
        return None


# ====================================================================
# 1. SPRING TOTAL, AM, PM
# ====================================================================
print(f"\n{'='*70}")
print("1. SPRING DST EFFECT (NYC+Chicago+LA, corrected panel)")
print("="*70)

for label, col in [("Total crashes", "total"), ("AM crashes (6-10)", "am"), ("PM crashes (4-7)", "pm")]:
    r = did_cluster(spring, col)
    sub_spring = spring[(spring["is_weekend"] == 0) & (abs(spring["days_from_dst"]) <= 14)]
    mean_y = sub_spring[col].mean()
    pct = r["coef"] / mean_y * 100 if mean_y > 0 else 0
    sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
    print(f"  {label:20s}: {r['coef']:+8.2f} ({pct:+.1f}%) "
          f"[{r['ci_l']:+.1f}, {r['ci_u']:+.1f}] p={r['pval']:.4f} {sig} n={r['n']} k={r['k']}")
    results[f"spring_{col}"] = {**r, "pct": pct, "mean": mean_y}

# Weather-controlled
r_w = did_cluster(spring, "total", weather_ctrl=True)
sig = "***" if r_w["pval"] < 0.01 else "**" if r_w["pval"] < 0.05 else "*" if r_w["pval"] < 0.10 else ""
print(f"  {'+ weather ctrl':20s}: {r_w['coef']:+8.2f} p={r_w['pval']:.4f} {sig} n={r_w['n']}")
results["spring_total_weather"] = r_w

# ====================================================================
# 2. FALL SYMMETRY
# ====================================================================
print(f"\n{'='*70}")
print("2. FALL DST EFFECT (corrected panel)")
print("="*70)

for label, col in [("Total crashes", "total"), ("AM crashes", "am")]:
    r = did_cluster(fall, col)
    sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
    print(f"  {label:20s}: {r['coef']:+8.2f} [{r['ci_l']:+.1f}, {r['ci_u']:+.1f}] "
          f"p={r['pval']:.4f} {sig} n={r['n']} k={r['k']}")
    results[f"fall_{col}"] = r

# ====================================================================
# 3. SPRING-FALL INTERACTION TEST
# ====================================================================
print(f"\n{'='*70}")
print("3. SPRING-FALL INTERACTION TEST")
print("="*70)

both = panel[(panel["is_weekend"] == 0) & (abs(panel["days_from_dst"]) <= 14)].copy()
both["post"] = ((both["days_from_dst"] >= 1) & (both["days_from_dst"] <= 5)).astype(float)
both["is_spring"] = (both["dst_type"] == "spring").astype(float)
both["post_x_spring"] = both["post"] * both["is_spring"]
le = LabelEncoder()
both["fe"] = le.fit_transform(both["city_year"])
parts = [both[["post", "is_spring", "post_x_spring"]].reset_index(drop=True),
         pd.get_dummies(both["dow"], prefix="d", drop_first=True, dtype=float).reset_index(drop=True),
         pd.get_dummies(both["fe"], prefix="f", drop_first=True, dtype=float).reset_index(drop=True)]
X_int = sm.add_constant(pd.concat(parts, axis=1))
model_int = sm.OLS(both["total"].values, X_int).fit(
    cov_type='cluster', cov_kwds={'groups': both["city_year"].values})
sig = "***" if model_int.pvalues["post_x_spring"] < 0.01 else \
      "**" if model_int.pvalues["post_x_spring"] < 0.05 else \
      "*" if model_int.pvalues["post_x_spring"] < 0.10 else ""
print(f"  post: {model_int.params['post']:+.2f} p={model_int.pvalues['post']:.4f}")
print(f"  is_spring: {model_int.params['is_spring']:+.2f} p={model_int.pvalues['is_spring']:.4f}")
print(f"  post_x_spring: {model_int.params['post_x_spring']:+.2f} "
      f"p={model_int.pvalues['post_x_spring']:.4f} {sig} n={len(both)}")
results["spring_fall_interaction"] = {
    "coef_post": float(model_int.params["post"]),
    "pval_post": float(model_int.pvalues["post"]),
    "coef_is_spring": float(model_int.params["is_spring"]),
    "pval_is_spring": float(model_int.pvalues["is_spring"]),
    "coef_interaction": float(model_int.params["post_x_spring"]),
    "pval_interaction": float(model_int.pvalues["post_x_spring"]),
    "n": len(both)
}

# AM vs PM interaction (spring only)
spring_wd = spring[(spring["is_weekend"] == 0) & (abs(spring["days_from_dst"]) <= 14)].copy()
spring_wd["post"] = ((spring_wd["days_from_dst"] >= 1) & (spring_wd["days_from_dst"] <= 5)).astype(float)
spring_wd["pm_minus_am"] = spring_wd["pm"] - spring_wd["am"]
le2 = LabelEncoder()
spring_wd["fe"] = le2.fit_transform(spring_wd["city_year"])
parts2 = [spring_wd[["post"]].reset_index(drop=True),
          pd.get_dummies(spring_wd["dow"], prefix="d", drop_first=True, dtype=float).reset_index(drop=True),
          pd.get_dummies(spring_wd["fe"], prefix="f", drop_first=True, dtype=float).reset_index(drop=True)]
X_pm = sm.add_constant(pd.concat(parts2, axis=1))
model_pm = sm.OLS(spring_wd["pm_minus_am"].values, X_pm).fit(
    cov_type='cluster', cov_kwds={'groups': spring_wd["city_year"].values})
sig = "*" if model_pm.pvalues["post"] < 0.10 else ""
print(f"  PM-AM difference (spring): {model_pm.params['post']:+.2f} "
      f"p={model_pm.pvalues['post']:.4f} {sig} n={len(spring_wd)}")
results["pm_am_interaction"] = {
    "coef": float(model_pm.params["post"]),
    "pval": float(model_pm.pvalues["post"]),
    "n": len(spring_wd)
}

# ====================================================================
# 4. CITY HETEROGENEITY (leave-one-out)
# ====================================================================
print(f"\n{'='*70}")
print("4. CITY HETEROGENEITY")
print("="*70)

# Individual city results
for city in ["nyc", "chicago", "losangeles"]:
    city_data = spring[spring["city"] == city]
    sub = city_data[(city_data["is_weekend"] == 0) & (abs(city_data["days_from_dst"]) <= 14)].copy()
    if len(sub) < 50:
        print(f"  {city}: insufficient obs ({len(sub)}), skipping")
        continue
    sub["post"] = ((sub["days_from_dst"] >= 1) & (sub["days_from_dst"] <= 5)).astype(float)
    le = LabelEncoder()
    sub["yr_enc"] = le.fit_transform(sub["dst_year"])
    dd = pd.get_dummies(sub["dow"], prefix="d", drop_first=True, dtype=float)
    dy = pd.get_dummies(sub["yr_enc"], prefix="y", drop_first=True, dtype=float)
    X = sm.add_constant(pd.concat([sub[["post"]].reset_index(drop=True),
                                    dd.reset_index(drop=True), dy.reset_index(drop=True)], axis=1))
    model = sm.OLS(sub["total"].values, X).fit(cov_type='HC1')
    c = model.params["post"]
    p = model.pvalues["post"]
    m = sub["total"].mean()
    sig = "**" if p < 0.05 else "*" if p < 0.10 else ""
    print(f"  {city:15s}: {c:+7.1f} ({c/m*100:+.1f}%) p={p:.4f} {sig} "
          f"mean={m:.0f} n={len(sub)}")
    results[f"city_{city}"] = {"coef": float(c), "pval": float(p),
                                "pct": float(c/m*100), "mean": float(m), "n": len(sub)}

# Leave-one-out: drop each city and re-run pooled regression
print("\n  Leave-one-out sensitivity:")
for drop_city in ["nyc", "chicago", "losangeles"]:
    loo_data = spring[spring["city"] != drop_city]
    r = did_cluster(loo_data, "total")
    sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
    print(f"  Without {drop_city:15s}: {r['coef']:+8.2f} p={r['pval']:.4f} {sig} n={r['n']}")
    results[f"leave_one_out_{drop_city}"] = r

# ====================================================================
# 5. BANDWIDTH SENSITIVITY
# ====================================================================
print(f"\n{'='*70}")
print("5. BANDWIDTH SENSITIVITY (spring, 3 cities)")
print("="*70)

bw_rows = []
for bw in [7, 10, 14, 21]:
    r = did_cluster(spring, "total", bw=bw)
    sig = "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
    print(f"  bw={bw:2d}: {r['coef']:+8.2f} p={r['pval']:.4f} {sig} n={r['n']} k={r['k']}")
    bw_rows.append({"bw": bw, **r})
results["bandwidth"] = bw_rows

# ====================================================================
# 6. POISSON REGRESSION
# ====================================================================
print(f"\n{'='*70}")
print("6. POISSON REGRESSION (spring, 3 cities)")
print("="*70)

for label, col in [("Total crashes", "total"), ("AM crashes", "am"), ("PM crashes", "pm")]:
    r = poisson_did(spring, col)
    if r:
        sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
        print(f"  {label:20s}: {r['coef']:+.4f} ({np.exp(r['coef'])-1:+.1%}) "
              f"p={r['pval']:.4f} {sig} n={r['n']}")
        results[f"poisson_spring_{col}"] = r

# ====================================================================
# 7. COMPARISON: ORIGINAL vs CORRECTED
# ====================================================================
print(f"\n{'='*70}")
print("7. COMPARISON: ORIGINAL (zero-filled) vs CORRECTED (drop missing)")
print("="*70)

orig = {
    "spring_total": {"coef": 6.019, "pval": 0.0105, "n": 840},
    "spring_am": {"coef": -0.519, "pval": 0.6137, "n": 840},
    "spring_pm": {"coef": 2.214, "pval": 0.0134, "n": 840},
    "fall_total": {"coef": -7.176, "pval": 0.0292, "n": 840},
}

print(f"\n  {'Specification':30s} | {'Orig coef':>10s} {'Orig p':>8s} {'Orig n':>6s} | "
      f"{'Fix coef':>10s} {'Fix p':>8s} {'Fix n':>6s}")
print("  " + "-" * 95)

for key in ["spring_total", "spring_am", "spring_pm", "fall_total"]:
    o = orig[key]
    f = results[key]
    label = key.replace("_", " ")
    print(f"  {label:30s} | {o['coef']:+10.3f} {o['pval']:8.4f} {o['n']:6d} | "
          f"{f['coef']:+10.3f} {f['pval']:8.4f} {f['n']:6d}")

results["comparison"] = {
    "original_issue": "Missing city-day observations zero-filled instead of dropped",
    "original_n_spring_bw14": 840,
    "corrected_n_spring_bw14": results["spring_total"]["n"],
    "missing_obs_spring_bw14": 840 - results["spring_total"]["n"],
    "missing_cause": {
        "chicago_2012_2015": "Data starts 2013-03-03",
        "losangeles_2025": "Data ends 2025-03-08",
        "nyc_2012": "Data starts 2012-07-01"
    }
}

# ====================================================================
# SAVE RESULTS
# ====================================================================
with open(RESULTS_DIR / "round4_fixed_panel.json", "w") as f:
    json.dump(results, f, indent=2, default=str)

print(f"\n{'='*70}")
print("ALL RESULTS SAVED")
print("="*70)
print(f"  Results:    {RESULTS_DIR / 'round4_fixed_panel.json'}")
print(f"  Coverage:   {RESULTS_DIR / 'panel_coverage.csv'}")

# Final summary
print(f"\n{'='*70}")
print("CORRECTED PANEL SUMMARY")
print("="*70)
print(f"\n  Panel sizes (bw=14, weekdays):")
print(f"    Original (zero-filled):  spring=840, fall=840")
print(f"    Corrected (drop missing): spring={results['spring_total']['n']}, fall={results['fall_total']['n']}")

print(f"\n  Spring total crashes (primary result):")
r = results["spring_total"]
print(f"    Coefficient: {r['coef']:+.2f} ({r['pct']:+.1f}%)")
print(f"    95% CI: [{r['ci_l']:+.1f}, {r['ci_u']:+.1f}]")
print(f"    p-value: {r['pval']:.4f}")
print(f"    Clusters: {r['k']}")

sig_str = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else "n.s."
print(f"    Significance: {sig_str}")
