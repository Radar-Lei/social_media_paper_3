"""
Round 4 Reidentification: Alternative strategies after calendar confounding discovery.

Background: With bw=14, flexible calendar controls (polynomials/splines of |days_from_dst|)
completely absorb the spring DST effect (p>0.89). This script tests whether DST effects
persist under more rigorous identification strategies:

1. Event Study Design (primary specification)
   - Daily coefficients for days_from_dst = -14 to +14
   - Reference: days -1 and 0 (jointly omitted)
   - Pre-trend test: joint F-test on days -14 to -2
   - Separate results for bw=14, bw=10, bw=7

2. Narrower Windows
   - bw=10 (previously p=0.062) with event study
   - bw=7 with event study

3. Alternative Calendar Controls
   - Linear trend in days_from_dst (most conservative)
   - Day-of-year fixed effects
   - Check if real DST survives

4. Fall DST Verification
   - Fall not affected by March seasonal trends
   - Event study with pre-trend test
   - Placebo test for fall

Output: results/round4_reidentification.json
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy.stats import norm
import json
import calendar
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ====================================================================
# DATA LOADING (same as script 16: no zero-filling)
# ====================================================================
print("Loading crash data (3 cities, no zero-filling)...")

nyc = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_time"])
nyc["date"] = pd.to_datetime(nyc["crash_date"], errors="coerce").dt.normalize()
nyc["hour"] = pd.to_numeric(nyc["crash_time"].str.split(":").str[0], errors="coerce")
nyc = nyc.dropna(subset=["date"])
nyc["city"] = "nyc"
print(f"  NYC: {len(nyc):,} records")

chi = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                   usecols=["crash_date", "crash_hour"])
chi["date"] = pd.to_datetime(chi["crash_date"], errors="coerce").dt.normalize()
chi["hour"] = pd.to_numeric(chi["crash_hour"], errors="coerce")
chi = chi.dropna(subset=["date"])
chi["city"] = "chicago"
print(f"  Chicago: {len(chi):,} records")

la = pd.read_csv(BASE_DIR / "data/crashes/la_crashes.csv", low_memory=False)
la["date"] = pd.to_datetime(la["date_occ"], errors="coerce").dt.normalize()
la["hour"] = pd.to_numeric(la["time_occ"].astype(str).str[:2], errors="coerce")
la = la.dropna(subset=["date"])
la["city"] = "losangeles"
print(f"  LA: {len(la):,} records")

raw = pd.concat([nyc[["date", "hour", "city"]],
                 chi[["date", "hour", "city"]],
                 la[["date", "hour", "city"]]])

# Aggregate to city-day
daily = raw.groupby(["date", "city"]).agg(total=("hour", "count")).reset_index()
am = raw[(raw["hour"] >= 6) & (raw["hour"] < 10)].groupby(["date", "city"]).size().reset_index(name="am")
pm = raw[(raw["hour"] >= 16) & (raw["hour"] < 19)].groupby(["date", "city"]).size().reset_index(name="pm")
daily = daily.merge(am, on=["date", "city"], how="left").merge(pm, on=["date", "city"], how="left")
daily["am"] = daily["am"].fillna(0).astype(int)
daily["pm"] = daily["pm"].fillna(0).astype(int)
print(f"  Total city-day observations: {len(daily):,}")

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

# Build panel (drop missing, no zero-fill)
def build_panel(dst_events, bw=14, weekdays_only=True):
    """Build analysis panel, dropping missing city-days."""
    rows = []
    for ev in dst_events:
        for delta in range(-bw, bw + 1):
            d = ev["date"] + timedelta(days=delta)
            for city in ["nyc", "chicago", "losangeles"]:
                dd = daily[(daily["date"] == pd.Timestamp(d)) & (daily["city"] == city)]
                if len(dd) == 0:
                    continue  # KEY: skip, not zero-fill
                row = dd.iloc[0]
                dow = pd.Timestamp(d).dayofweek
                if weekdays_only and dow >= 5:
                    continue
                rows.append({
                    "date": d,
                    "city": city,
                    "dst_type": ev["type"],
                    "dst_year": ev["year"],
                    "days_from_dst": delta,
                    "dow": dow,
                    "is_weekend": int(dow >= 5),
                    "total": int(row["total"]),
                    "am": int(row["am"]),
                    "pm": int(row["pm"]),
                    "city_year": f"{city}_{ev['year']}",
                    "day_of_year": pd.Timestamp(d).timetuple().tm_yday,
                })
    return pd.DataFrame(rows)

dst_events = get_dst()
spring_events = [e for e in dst_events if e["type"] == "spring"]
fall_events = [e for e in dst_events if e["type"] == "fall"]

print(f"\nBuilding panels...")
panel_spring_14 = build_panel(spring_events, bw=14, weekdays_only=True)
panel_fall_14 = build_panel(fall_events, bw=14, weekdays_only=True)
print(f"  Spring bw=14: {len(panel_spring_14)} obs")
print(f"  Fall bw=14:   {len(panel_fall_14)} obs")

# Weather
weather = pd.concat([pd.read_csv(BASE_DIR / f"data/weather/{c}_weather.csv")
                      for c in ["nyc", "chicago", "losangeles"]])
weather["date"] = pd.to_datetime(weather["date"])
wp = weather.groupby("date").agg(tmax=("tmax", "mean"), precip=("precip", "mean")).reset_index()
panel_spring_14 = panel_spring_14.merge(wp, on="date", how="left")

all_results = {}


# ====================================================================
# HELPER: Event Study (city FE + year FE + DOW FE approach)
# ====================================================================
def run_event_study(panel, outcome="total", ref_days=None, cluster_var="city_year",
                    extra_controls=None):
    """
    Event study: estimate daily coefficients for each days_from_dst value.

    Method: city FE + year FE + DOW FE (5 dummies, drop one) + daily event dummies
    (omit reference days). With a constant. Cluster SEs by city_year.

    Using city+year FE (separate) instead of city_year FE because city_year FE
    would perfectly predict daily dummies (each city_year has one obs per day).

    CRITICAL: must include ALL 5 weekday DOW dummies (drop_first=True gives 4,
    but we need all 5 to avoid daily dummies absorbing DOW effects). We include
    a constant and let statsmodels handle collinearity by dropping one DOW.
    """
    if ref_days is None:
        ref_days = [-1, 0]

    sub = panel.copy()
    days_range = sorted(sub["days_from_dst"].unique())

    # City FE (drop first)
    city_dummies = pd.get_dummies(sub["city"], prefix="city", drop_first=True, dtype=float)
    city_cols = list(city_dummies.columns)

    # Year FE (drop first)
    sub["year_num"] = sub["dst_year"]
    year_dummies = pd.get_dummies(sub["year_num"], prefix="yr", drop_first=True, dtype=float)
    year_cols = list(year_dummies.columns)

    # DOW FE: include ALL 5 weekday dummies (0=Mon through 4=Fri)
    # Use pd.get_dummies with drop_first to avoid collinearity with constant
    sub["dow_factor"] = sub["dow"].astype("category")
    dow_dummies = pd.get_dummies(sub["dow_factor"], prefix="dow", drop_first=True, dtype=float)
    dow_cols = list(dow_dummies.columns)

    # Daily event dummies (omit reference days)
    day_cols = []
    for d in days_range:
        if d in ref_days:
            continue
        col_name = f"d_{d}"
        sub[col_name] = (sub["days_from_dst"] == d).astype(float)
        day_cols.append(col_name)

    # Extra controls
    ctrl_cols = []
    if extra_controls is not None:
        for c in extra_controls:
            sub[c] = extra_controls[c].values
            ctrl_cols.append(c)

    # Assemble design matrix WITH constant
    fe_cols = city_cols + year_cols + dow_cols
    all_x = fe_cols + day_cols + ctrl_cols

    # Build X as dense array
    X_parts = [city_dummies.values, year_dummies.values, dow_dummies.values]
    X_parts.append(sub[day_cols].values)
    if ctrl_cols:
        X_parts.append(sub[ctrl_cols].values)
    X_raw = np.hstack(X_parts)
    X = sm.add_constant(X_raw)

    y = sub[outcome].values
    groups = sub[cluster_var].values

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': groups})

    # Normalize attributes to numpy arrays for consistent indexing
    params = np.asarray(model.params).flatten()
    bse = np.asarray(model.bse).flatten()
    pvalues = np.asarray(model.pvalues).flatten()
    cov_mat = np.asarray(model.cov_params())

    # Column offsets: constant at 0, FE at 1..len(fe_cols), daily dummies after that
    day_offset = 1 + len(fe_cols)  # +1 for constant
    ci_table = model.conf_int()
    ci_get = lambda idx: ci_table[idx] if not hasattr(ci_table, 'iloc') else ci_table.iloc[idx]

    daily_coefs = []
    for i_d, d in enumerate(days_range):
        if d in ref_days:
            daily_coefs.append({
                "day": int(d),
                "coef": 0.0,
                "se": 0.0,
                "pval": None,
                "ci_l": 0.0,
                "ci_u": 0.0,
                "is_ref": True,
            })
        else:
            col_name = f"d_{d}"
            idx = day_cols.index(col_name) + day_offset
            ci = ci_get(idx)
            daily_coefs.append({
                "day": int(d),
                "coef": round(float(params[idx]), 4),
                "se": round(float(bse[idx]), 4),
                "pval": round(float(pvalues[idx]), 4),
                "ci_l": round(float(ci[0]), 4),
                "ci_u": round(float(ci[1]), 4),
                "is_ref": False,
            })

    # Pre-trend F-test
    pre_period_days = [d for d in days_range if d < min(ref_days) and d not in ref_days]
    post_period_days = [d for d in days_range if d > max(ref_days) and d not in ref_days]

    pre_trend_f = None
    pre_cols = [f"d_{d}" for d in pre_period_days]
    if pre_cols:
        try:
            r_matrix = np.zeros((len(pre_cols), len(all_x) + 1))
            for i, col in enumerate(pre_cols):
                r_matrix[i, day_cols.index(col) + day_offset] = 1.0
            f_test = model.f_test(r_matrix)
            pre_trend_f = {
                "f_stat": round(float(f_test.fvalue), 4),
                "pval": round(float(f_test.pvalue), 4),
                "n_pre_days": len(pre_cols),
                "interpretation": ("Pre-trend NOT rejected (p > 0.10): supports parallel trends"
                                  if f_test.pvalue > 0.10
                                  else ("Pre-trend rejected (p <= 0.05): serious concern"
                                        if f_test.pvalue <= 0.05
                                        else "Pre-trend marginally rejected (0.05 < p <= 0.10)"))
            }
        except Exception as e:
            pre_trend_f = {"error": str(e)}

    # Post-trend F-test
    post_trend_f = None
    post_cols = [f"d_{d}" for d in post_period_days]
    if post_cols:
        try:
            r_matrix = np.zeros((len(post_cols), len(all_x) + 1))
            for i, col in enumerate(post_cols):
                r_matrix[i, day_cols.index(col) + day_offset] = 1.0
            f_test = model.f_test(r_matrix)
            post_trend_f = {
                "f_stat": round(float(f_test.fvalue), 4),
                "pval": round(float(f_test.pvalue), 4),
                "n_post_days": len(post_cols),
            }
        except Exception as e:
            post_trend_f = {"error": str(e)}

    # Marginal effect of post (days +1 to +5 combined)
    post_1_5_cols = [f"d_{d}" for d in [1, 2, 3, 4, 5] if f"d_{d}" in day_cols]
    marginal_post = None
    if post_1_5_cols:
        indices = [day_cols.index(c) + day_offset for c in post_1_5_cols]
        coef_sum = sum(params[i] for i in indices)
        var_sum = 0
        for i1 in indices:
            for i2 in indices:
                var_sum += cov_mat[i1, i2]
        se_sum = np.sqrt(max(var_sum, 0))
        if se_sum > 0:
            marginal_post = {
                "coef": round(float(coef_sum), 4),
                "se": round(float(se_sum), 4),
                "pval": round(float(2 * (1 - norm.cdf(abs(coef_sum / se_sum)))), 4),
            }

    # R-squared
    r2 = round(float(model.rsquared), 4)

    return {
        "daily_coefs": daily_coefs,
        "pre_trend_f_test": pre_trend_f,
        "post_trend_f_test": post_trend_f,
        "marginal_post_1_5": marginal_post,
        "n_obs": int(len(sub)),
        "n_clusters": int(sub[cluster_var].nunique()),
        "r_squared_within": r2,
        "ref_days": ref_days,
    }


def run_did(panel, outcome="total", cluster_var="city_year",
            extra_controls=None, post_window=(1, 5)):
    """Standard DiD: post indicator for days in [post_lo, post_hi].
    Uses deviation-from-reference method to absorb city_year FE."""
    sub = panel.copy()
    sub["post"] = ((sub["days_from_dst"] >= post_window[0]) &
                   (sub["days_from_dst"] <= post_window[1])).astype(float)

    # Compute reference (pre) mean per entity to absorb FE
    pre_data = sub[sub["post"] == 0]
    ref_mean = pre_data.groupby(cluster_var)[outcome].mean()
    ref_post_mean = pre_data.groupby(cluster_var)["post"].mean()
    sub["y_dev"] = sub[outcome] - sub[cluster_var].map(ref_mean)

    # DOW dummies (deviated from ref mean)
    for dow_val in range(1, 5):
        col = f"dow_{dow_val}"
        sub[col] = (sub["dow"] == dow_val).astype(float)
    dow_cols = [f"dow_{v}" for v in range(1, 5)]

    all_x = ["post"] + dow_cols
    if extra_controls is not None:
        # First assign extra controls to sub so we can compute entity means
        for c in extra_controls.columns:
            sub[c] = extra_controls[c].values
        # Then compute entity means from sub (pre period only) and deviate
        pre_idx = sub["post"] == 0
        for c in extra_controls.columns:
            ctrl_ref_mean = sub.loc[pre_idx].groupby(cluster_var)[c].mean()
            sub[c] = sub[c] - sub[cluster_var].map(ctrl_ref_mean)
            all_x.append(c)

    X = sm.add_constant(sub[all_x].values)
    y = sub["y_dev"].values

    model = sm.OLS(y, X).fit(cov_type='cluster',
                               cov_kwds={'groups': sub[cluster_var].values})

    ci_arr = model.conf_int()
    ci = ci_arr.iloc[1] if hasattr(ci_arr, 'iloc') else ci_arr[1]
    p = np.asarray(model.params).flatten()
    b = np.asarray(model.bse).flatten()
    pv = np.asarray(model.pvalues).flatten()
    return {
        "coef": round(float(p[1]), 4),
        "se": round(float(b[1]), 4),
        "pval": round(float(pv[1]), 4),
        "ci_l": round(float(ci[0]), 4),
        "ci_u": round(float(ci[1]), 4),
        "n": int(len(sub)),
        "k": int(sub[cluster_var].nunique()),
    }


# ====================================================================
# 1. EVENT STUDY DESIGN (PRIMARY SPECIFICATION)
# ====================================================================
print("\n" + "=" * 70)
print("1. EVENT STUDY DESIGN: Spring DST, bw=14")
print("=" * 70)

es_spring_14 = run_event_study(panel_spring_14, outcome="total", ref_days=[-1, 0])

print(f"\n  Daily coefficients (ref: days -1, 0):")
print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}  {'CI_lo':>8s}  {'CI_hi':>8s}")
for dc in es_spring_14["daily_coefs"]:
    ref_mark = " [REF]" if dc["is_ref"] else ""
    sig = ""
    if dc["pval"] is not None:
        sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
    p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
    print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  "
          f"{p_str:>7s}  {dc['ci_l']:8.2f}  {dc['ci_u']:8.2f}{sig}{ref_mark}")

pt = es_spring_14["pre_trend_f_test"]
if pt and "f_stat" in pt:
    print(f"\n  Pre-trend F-test (days -14 to -2 jointly = 0):")
    print(f"    F = {pt['f_stat']:.3f}, p = {pt['pval']:.4f}")
    print(f"    {pt['interpretation']}")

mp = es_spring_14["marginal_post_1_5"]
if mp:
    print(f"\n  Marginal effect (days +1 to +5 sum): {mp['coef']:+.2f} (SE={mp['se']:.2f}, p={mp['pval']:.4f})")

print(f"  N = {es_spring_14['n_obs']}, Clusters = {es_spring_14['n_clusters']}, R2_within = {es_spring_14['r_squared_within']}")

all_results["event_study_spring_bw14"] = es_spring_14


# ====================================================================
# 2. NARROWER WINDOWS: Event Study with bw=10 and bw=7
# ====================================================================
print("\n" + "=" * 70)
print("2. NARROWER WINDOWS: Event Study")
print("=" * 70)

for bw in [10, 7]:
    print(f"\n  --- bw = {bw} ---")
    panel_bw = build_panel(spring_events, bw=bw, weekdays_only=True)
    es_bw = run_event_study(panel_bw, outcome="total", ref_days=[-1, 0])

    print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}")
    for dc in es_bw["daily_coefs"]:
        ref_mark = " [REF]" if dc["is_ref"] else ""
        sig = ""
        if dc["pval"] is not None:
            sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
        p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
        print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  {p_str:>7s}{sig}{ref_mark}")

    pt = es_bw["pre_trend_f_test"]
    if pt and "f_stat" in pt:
        print(f"  Pre-trend F-test: F = {pt['f_stat']:.3f}, p = {pt['pval']:.4f}")
        print(f"    {pt['interpretation']}")

    mp = es_bw["marginal_post_1_5"]
    if mp:
        print(f"  Marginal +1 to +5: {mp['coef']:+.2f} (p={mp['pval']:.4f})")

    print(f"  N = {es_bw['n_obs']}, Clusters = {es_bw['n_clusters']}")

    all_results[f"event_study_spring_bw{bw}"] = es_bw


# ====================================================================
# 3. ALTERNATIVE CALENDAR CONTROLS
# ====================================================================
print("\n" + "=" * 70)
print("3. ALTERNATIVE CALENDAR CONTROLS")
print("=" * 70)

calendar_ctrl_results = {}

# 3A: Linear trend in days_from_dst
print("\n  --- 3A: Linear trend in days_from_dst ---")
sub = panel_spring_14.copy()
sub["days_linear"] = sub["days_from_dst"].astype(float)
res_linear = run_did(sub, outcome="total", extra_controls=sub[["days_linear"]])
sig = "***" if res_linear["pval"] < 0.01 else "**" if res_linear["pval"] < 0.05 else "*" if res_linear["pval"] < 0.10 else ""
print(f"  Spring DST (linear trend): {res_linear['coef']:+.2f}, p={res_linear['pval']:.4f} {sig} (n={res_linear['n']})")
calendar_ctrl_results["spring_linear_trend"] = res_linear

# 3A2: Linear trend, fall
sub_fall = panel_fall_14.copy()
sub_fall["days_linear"] = sub_fall["days_from_dst"].astype(float)
res_fall_linear = run_did(sub_fall, outcome="total", extra_controls=sub_fall[["days_linear"]])
sig = "***" if res_fall_linear["pval"] < 0.01 else "**" if res_fall_linear["pval"] < 0.05 else "*" if res_fall_linear["pval"] < 0.10 else ""
print(f"  Fall DST (linear trend):   {res_fall_linear['coef']:+.2f}, p={res_fall_linear['pval']:.4f} {sig} (n={res_fall_linear['n']})")
calendar_ctrl_results["fall_linear_trend"] = res_fall_linear

# 3B: Day-of-year fixed effects (within 14-day window, this is very coarse)
print("\n  --- 3B: Day-of-year fixed effects ---")
sub = panel_spring_14.copy()
doy_dummies = pd.get_dummies(sub["day_of_year"], prefix="doy", drop_first=True, dtype=float)
res_doy = run_did(sub, outcome="total", extra_controls=doy_dummies)
sig = "***" if res_doy["pval"] < 0.01 else "**" if res_doy["pval"] < 0.05 else "*" if res_doy["pval"] < 0.10 else ""
print(f"  Spring DST (+ DOY FE):     {res_doy['coef']:+.2f}, p={res_doy['pval']:.4f} {sig} (n={res_doy['n']})")
calendar_ctrl_results["spring_doy_fe"] = res_doy

# 3B2: DOY FE for fall
sub_fall = panel_fall_14.copy()
doy_dummies_f = pd.get_dummies(sub_fall["day_of_year"], prefix="doy", drop_first=True, dtype=float)
res_doy_fall = run_did(sub_fall, outcome="total", extra_controls=doy_dummies_f)
sig = "***" if res_doy_fall["pval"] < 0.01 else "**" if res_doy_fall["pval"] < 0.05 else "*" if res_doy_fall["pval"] < 0.10 else ""
print(f"  Fall DST (+ DOY FE):       {res_doy_fall['coef']:+.2f}, p={res_doy_fall['pval']:.4f} {sig} (n={res_doy_fall['n']})")
calendar_ctrl_results["fall_doy_fe"] = res_doy_fall

# 3C: Quadratic trend in days_from_dst
print("\n  --- 3C: Quadratic trend in days_from_dst ---")
sub = panel_spring_14.copy()
sub["days_linear"] = sub["days_from_dst"].astype(float)
sub["days_quad"] = sub["days_from_dst"].astype(float) ** 2
res_quad = run_did(sub, outcome="total", extra_controls=sub[["days_linear", "days_quad"]])
sig = "***" if res_quad["pval"] < 0.01 else "**" if res_quad["pval"] < 0.05 else "*" if res_quad["pval"] < 0.10 else ""
print(f"  Spring DST (quadratic):    {res_quad['coef']:+.2f}, p={res_quad['pval']:.4f} {sig} (n={res_quad['n']})")
calendar_ctrl_results["spring_quadratic_trend"] = res_quad

# 3D: Weather controls
print("\n  --- 3D: Weather controls (tmax + precip) ---")
sub = panel_spring_14.copy()
sub["tmax_fill"] = sub["tmax"].fillna(sub["tmax"].median())
sub["precip_fill"] = sub["precip"].fillna(0)
res_weather = run_did(sub, outcome="total", extra_controls=sub[["tmax_fill", "precip_fill"]])
sig = "***" if res_weather["pval"] < 0.01 else "**" if res_weather["pval"] < 0.05 else "*" if res_weather["pval"] < 0.10 else ""
print(f"  Spring DST (+ weather):    {res_weather['coef']:+.2f}, p={res_weather['pval']:.4f} {sig} (n={res_weather['n']})")
calendar_ctrl_results["spring_weather"] = res_weather

# 3E: Linear trend + weather combined
print("\n  --- 3E: Linear trend + weather ---")
sub = panel_spring_14.copy()
sub["days_linear"] = sub["days_from_dst"].astype(float)
sub["tmax_fill"] = sub["tmax"].fillna(sub["tmax"].median())
sub["precip_fill"] = sub["precip"].fillna(0)
res_lin_wx = run_did(sub, outcome="total",
                      extra_controls=sub[["days_linear", "tmax_fill", "precip_fill"]])
sig = "***" if res_lin_wx["pval"] < 0.01 else "**" if res_lin_wx["pval"] < 0.05 else "*" if res_lin_wx["pval"] < 0.10 else ""
print(f"  Spring DST (linear+wx):    {res_lin_wx['coef']:+.2f}, p={res_lin_wx['pval']:.4f} {sig} (n={res_lin_wx['n']})")
calendar_ctrl_results["spring_linear_weather"] = res_lin_wx

# 3F: Linear trend at different bandwidths
print("\n  --- 3F: Linear trend at different bandwidths ---")
for bw in [7, 10, 14]:
    panel_bw = build_panel(spring_events, bw=bw, weekdays_only=True)
    sub_bw = panel_bw.copy()
    sub_bw["days_linear"] = sub_bw["days_from_dst"].astype(float)
    res_bw = run_did(sub_bw, outcome="total", extra_controls=sub_bw[["days_linear"]])
    sig = "***" if res_bw["pval"] < 0.01 else "**" if res_bw["pval"] < 0.05 else "*" if res_bw["pval"] < 0.10 else ""
    print(f"  bw={bw}: {res_bw['coef']:+.2f}, p={res_bw['pval']:.4f} {sig} (n={res_bw['n']})")
    calendar_ctrl_results[f"spring_linear_bw{bw}"] = res_bw

# Baseline (no calendar controls) for comparison
print("\n  --- Baseline (no calendar controls) for comparison ---")
res_base = run_did(panel_spring_14, outcome="total")
sig = "***" if res_base["pval"] < 0.01 else "**" if res_base["pval"] < 0.05 else "*" if res_base["pval"] < 0.10 else ""
print(f"  Spring DST (baseline):     {res_base['coef']:+.2f}, p={res_base['pval']:.4f} {sig} (n={res_base['n']})")
calendar_ctrl_results["spring_baseline"] = res_base

all_results["calendar_controls"] = calendar_ctrl_results


# ====================================================================
# 4. FALL DST VERIFICATION
# ====================================================================
print("\n" + "=" * 70)
print("4. FALL DST VERIFICATION")
print("=" * 70)

# 4A: Event study for fall DST
print("\n  --- 4A: Event Study: Fall DST, bw=14 ---")
es_fall_14 = run_event_study(panel_fall_14, outcome="total", ref_days=[-1, 0])

print(f"\n  Daily coefficients (ref: days -1, 0):")
print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}  {'CI_lo':>8s}  {'CI_hi':>8s}")
for dc in es_fall_14["daily_coefs"]:
    ref_mark = " [REF]" if dc["is_ref"] else ""
    sig = ""
    if dc["pval"] is not None:
        sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
    p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
    print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  "
          f"{p_str:>7s}  {dc['ci_l']:8.2f}  {dc['ci_u']:8.2f}{sig}{ref_mark}")

pt_fall = es_fall_14["pre_trend_f_test"]
if pt_fall and "f_stat" in pt_fall:
    print(f"\n  Pre-trend F-test (days -14 to -2 jointly = 0):")
    print(f"    F = {pt_fall['f_stat']:.3f}, p = {pt_fall['pval']:.4f}")
    print(f"    {pt_fall['interpretation']}")

mp_fall = es_fall_14["marginal_post_1_5"]
if mp_fall:
    print(f"\n  Marginal effect (days +1 to +5 sum): {mp_fall['coef']:+.2f} (SE={mp_fall['se']:.2f}, p={mp_fall['pval']:.4f})")

print(f"  N = {es_fall_14['n_obs']}, Clusters = {es_fall_14['n_clusters']}, R2_within = {es_fall_14['r_squared_within']}")

all_results["event_study_fall_bw14"] = es_fall_14

# 4B: Fall DiD at different bandwidths
print("\n  --- 4B: Fall DST DiD at different bandwidths ---")
fall_bw_results = {}
for bw in [7, 10, 14]:
    panel_fall_bw = build_panel(fall_events, bw=bw, weekdays_only=True)
    if len(panel_fall_bw) < 30:
        continue
    res = run_did(panel_fall_bw, outcome="total")
    sig = "***" if res["pval"] < 0.01 else "**" if res["pval"] < 0.05 else "*" if res["pval"] < 0.10 else ""
    print(f"  Fall bw={bw}: {res['coef']:+.2f}, p={res['pval']:.4f} {sig} (n={res['n']}, k={res['k']})")
    fall_bw_results[f"bw{bw}"] = res
all_results["fall_did_bandwidths"] = fall_bw_results

# 4C: Fall placebo tests
print("\n  --- 4C: Fall placebo tests ---")
fall_placebo = {}
for shift in [-14, -7, +7, +14]:
    fake_events = [{"date": e["date"] + timedelta(days=shift),
                    "type": e["type"], "year": e["year"]}
                   for e in fall_events]
    fake_panel = build_panel(fake_events, bw=14, weekdays_only=True)
    if len(fake_panel) < 30:
        fall_placebo[f"shift_{shift:+d}"] = {"note": "insufficient obs", "n": len(fake_panel)}
        continue
    res = run_did(fake_panel, outcome="total")
    sig = "***" if res["pval"] < 0.01 else "**" if res["pval"] < 0.05 else "*" if res["pval"] < 0.10 else ""
    print(f"  Fall shift {shift:+d}: {res['coef']:+.2f}, p={res['pval']:.4f} {sig} (n={res['n']})")
    fall_placebo[f"shift_{shift:+d}"] = res
all_results["fall_placebo"] = fall_placebo

# 4D: Fall with calendar controls
print("\n  --- 4D: Fall DST with calendar controls ---")
fall_calendar = {}

sub_f = panel_fall_14.copy()
sub_f["days_linear"] = sub_f["days_from_dst"].astype(float)
res_fl = run_did(sub_f, outcome="total", extra_controls=sub_f[["days_linear"]])
sig = "***" if res_fl["pval"] < 0.01 else "**" if res_fl["pval"] < 0.05 else "*" if res_fl["pval"] < 0.10 else ""
print(f"  Fall (linear trend): {res_fl['coef']:+.2f}, p={res_fl['pval']:.4f} {sig}")
fall_calendar["linear_trend"] = res_fl

sub_f2 = panel_fall_14.copy()
sub_f2["days_linear"] = sub_f2["days_from_dst"].astype(float)
sub_f2["days_quad"] = sub_f2["days_from_dst"].astype(float) ** 2
res_fq = run_did(sub_f2, outcome="total", extra_controls=sub_f2[["days_linear", "days_quad"]])
sig = "***" if res_fq["pval"] < 0.01 else "**" if res_fq["pval"] < 0.05 else "*" if res_fq["pval"] < 0.10 else ""
print(f"  Fall (quadratic):   {res_fq['coef']:+.2f}, p={res_fq['pval']:.4f} {sig}")
fall_calendar["quadratic_trend"] = res_fq

all_results["fall_calendar_controls"] = fall_calendar

# 4E: Spring-Fall comparison (joint panel, city+year FE approach)
print("\n  --- 4E: Spring-Fall joint comparison ---")

both_events = spring_events + fall_events
panel_both = build_panel(both_events, bw=14, weekdays_only=True)
panel_both["is_spring"] = (panel_both["dst_type"] == "spring").astype(float)
panel_both["post"] = ((panel_both["days_from_dst"] >= 1) &
                       (panel_both["days_from_dst"] <= 5)).astype(float)
panel_both["post_x_spring"] = panel_both["post"] * panel_both["is_spring"]

# City FE + Year FE + DOW FE
city_dum_j = pd.get_dummies(panel_both["city"], prefix="city", drop_first=True, dtype=float)
year_dum_j = pd.get_dummies(panel_both["dst_year"], prefix="yr", drop_first=True, dtype=float)
panel_both["dow_factor"] = panel_both["dow"].astype("category")
dow_dum_j = pd.get_dummies(panel_both["dow_factor"], prefix="dow", drop_first=True, dtype=float)

treat_vars = panel_both[["post", "is_spring", "post_x_spring"]].values
fe_vars = np.hstack([city_dum_j.values, year_dum_j.values, dow_dum_j.values])
X_j = sm.add_constant(np.hstack([fe_vars, treat_vars]))
y_j = panel_both["total"].values

model_j = sm.OLS(y_j, X_j).fit(cov_type='cluster',
                                cov_kwds={'groups': panel_both["city_year"].values})

pj = np.asarray(model_j.params).flatten()
bj = np.asarray(model_j.bse).flatten()
pvj = np.asarray(model_j.pvalues).flatten()

# Treatment variables start after constant + FE dummies
n_fe = fe_vars.shape[1]
idx_post = 1 + n_fe
idx_spring = 1 + n_fe + 1
idx_int = 1 + n_fe + 2

ci_j = model_j.conf_int()
ci_get_j = lambda idx: ci_j[idx] if not hasattr(ci_j, 'iloc') else ci_j.iloc[idx]

ci_post = ci_get_j(idx_post)
ci_spring = ci_get_j(idx_spring)
ci_int = ci_get_j(idx_int)

sig_int = "***" if pvj[idx_int] < 0.01 else \
          "**" if pvj[idx_int] < 0.05 else \
          "*" if pvj[idx_int] < 0.10 else ""
print(f"  post (base = fall): {pj[idx_post]:+.2f}, p={pvj[idx_post]:.4f}")
print(f"  is_spring:          {pj[idx_spring]:+.2f}, p={pvj[idx_spring]:.4f}")
print(f"  post_x_spring:      {pj[idx_int]:+.2f}, "
      f"p={pvj[idx_int]:.4f} {sig_int}")
print(f"  n={len(panel_both)}, clusters={panel_both['city_year'].nunique()}")

all_results["spring_fall_joint"] = {
    "post_fall": {"coef": round(float(pj[idx_post]), 4),
                  "se": round(float(bj[idx_post]), 4),
                  "pval": round(float(pvj[idx_post]), 4),
                  "ci_l": round(float(ci_post[0]), 4),
                  "ci_u": round(float(ci_post[1]), 4)},
    "is_spring": {"coef": round(float(pj[idx_spring]), 4),
                  "se": round(float(bj[idx_spring]), 4),
                  "pval": round(float(pvj[idx_spring]), 4),
                  "ci_l": round(float(ci_spring[0]), 4),
                  "ci_u": round(float(ci_spring[1]), 4)},
    "post_x_spring": {"coef": round(float(pj[idx_int]), 4),
                      "se": round(float(bj[idx_int]), 4),
                      "pval": round(float(pvj[idx_int]), 4),
                      "ci_l": round(float(ci_int[0]), 4),
                      "ci_u": round(float(ci_int[1]), 4)},
    "n": len(panel_both),
    "k": int(panel_both["city_year"].nunique()),
}


# ====================================================================
# 5. AM/PM DECOMPOSITION IN EVENT STUDY
# ====================================================================
print("\n" + "=" * 70)
print("5. AM/PM DECOMPOSITION IN EVENT STUDY")
print("=" * 70)

for period, col in [("AM (6-10)", "am"), ("PM (4-7)", "pm")]:
    print(f"\n  --- {period} ---")
    es = run_event_study(panel_spring_14, outcome=col, ref_days=[-1, 0])

    print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}")
    for dc in es["daily_coefs"]:
        ref_mark = " [REF]" if dc["is_ref"] else ""
        sig = ""
        if dc["pval"] is not None:
            sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
        p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
        print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  {p_str:>7s}{sig}{ref_mark}")

    pt = es["pre_trend_f_test"]
    if pt and "f_stat" in pt:
        print(f"  Pre-trend F: F={pt['f_stat']:.3f}, p={pt['pval']:.4f}")

    mp = es["marginal_post_1_5"]
    if mp:
        print(f"  Marginal +1 to +5: {mp['coef']:+.2f} (p={mp['pval']:.4f})")

    all_results[f"event_study_spring_bw14_{col}"] = es


# ====================================================================
# 6. EVENT STUDY WITH LINEAR TREND CONTROL
# ====================================================================
print("\n" + "=" * 70)
print("6. EVENT STUDY WITH LINEAR TREND CONTROL")
print("=" * 70)

for deg in [1, 2]:
    print(f"\n  --- Spring event study with polynomial trend (deg={deg}) ---")
    sub_t = panel_spring_14.copy()
    ctrl = pd.DataFrame()
    for d in range(1, deg + 1):
        ctrl[f"trend_{d}"] = sub_t["days_from_dst"].astype(float) ** d
    es_trend = run_event_study(sub_t, outcome="total",
                                ref_days=[-1, 0], extra_controls=ctrl)
    print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}")
    for dc in es_trend["daily_coefs"]:
        ref_mark = " [REF]" if dc["is_ref"] else ""
        sig = ""
        if dc["pval"] is not None:
            sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
        p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
        print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  {p_str:>7s}{sig}{ref_mark}")

    pt = es_trend["pre_trend_f_test"]
    if pt and "f_stat" in pt:
        print(f"  Pre-trend F: F={pt['f_stat']:.3f}, p={pt['pval']:.4f}")

    mp = es_trend["marginal_post_1_5"]
    if mp:
        print(f"  Marginal +1 to +5: {mp['coef']:+.2f} (p={mp['pval']:.4f})")

    all_results[f"event_study_spring_bw14_linear_trend_deg{deg}"] = es_trend


# ====================================================================
# 7. REDDIT EVENT STUDY
# ====================================================================
print("\n" + "=" * 70)
print("7. REDDIT EVENT STUDY")
print("=" * 70)

try:
    reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
    reddit["date"] = pd.to_datetime(reddit["date"])
    reddit["dst_date"] = pd.to_datetime(reddit["dst_date"])
    reddit["days_from_dst"] = (reddit["date"] - reddit["dst_date"]).dt.days

    # Filter to spring, weekdays
    reddit_spring = reddit[
        (reddit["dst_type"] == "spring_forward") &
        (reddit["days_from_dst"] >= -14) &
        (reddit["days_from_dst"] <= 14)
    ].copy()
    reddit_spring["dow"] = reddit_spring["date"].dt.dayofweek
    reddit_spring = reddit_spring[reddit_spring["dow"] < 5].copy()
    reddit_spring["year"] = reddit_spring["date"].dt.year
    reddit_spring["city_year"] = reddit_spring["subreddit"] + "_" + reddit_spring["year"].astype(str)

    print(f"  Reddit spring obs (bw=14, weekdays): {len(reddit_spring)}")

    # Rename subreddit to city for event study compatibility
    reddit_spring["city"] = reddit_spring["subreddit"]
    reddit_spring["dst_year"] = reddit_spring["year"]

    # Event study for total_posts
    es_reddit = run_event_study(reddit_spring, outcome="total_posts",
                                 ref_days=[-1, 0], cluster_var="city_year")

    # Sanity check: coefficients should be reasonable, not astronomical
    max_abs_coef = max(abs(dc["coef"]) for dc in es_reddit["daily_coefs"] if dc["coef"] != 0.0)
    if max_abs_coef > 1e6:
        print(f"  Reddit event study coefficients unstable (max |coef|={max_abs_coef:.0e}), skipping")
        all_results["event_study_reddit_spring_bw14"] = {
            "error": f"Numerical instability: max |coef|={max_abs_coef:.0e}",
            "note": "Likely multicollinearity with many subreddit-year FE and daily dummies"
        }
    else:
        print(f"\n  Reddit total_posts event study:")
        print(f"  {'Day':>5s}  {'Coef':>8s}  {'SE':>7s}  {'p-val':>7s}")
        for dc in es_reddit["daily_coefs"]:
            ref_mark = " [REF]" if dc["is_ref"] else ""
            sig = ""
            if dc["pval"] is not None:
                sig = "***" if dc["pval"] < 0.01 else "**" if dc["pval"] < 0.05 else "*" if dc["pval"] < 0.10 else ""
            p_str = f"{dc['pval']:.4f}" if dc["pval"] is not None else "  None"
            print(f"  {dc['day']:+5d}  {dc['coef']:8.2f}  {dc['se']:7.2f}  {p_str:>7s}{sig}{ref_mark}")

        pt = es_reddit["pre_trend_f_test"]
        if pt and "f_stat" in pt:
            print(f"  Pre-trend F: F={pt['f_stat']:.3f}, p={pt['pval']:.4f}")

        mp = es_reddit["marginal_post_1_5"]
        if mp:
            print(f"  Marginal +1 to +5: {mp['coef']:+.2f} (p={mp['pval']:.4f})")

        all_results["event_study_reddit_spring_bw14"] = es_reddit

        # Reddit commute_posts
        if "commute_posts" in reddit_spring.columns:
            es_reddit_commute = run_event_study(reddit_spring, outcome="commute_posts",
                                                 ref_days=[-1, 0], cluster_var="city_year")
            all_results["event_study_reddit_commute_bw14"] = es_reddit_commute
            mp_c = es_reddit_commute["marginal_post_1_5"]
            if mp_c:
                print(f"\n  Reddit commute_posts marginal +1 to +5: {mp_c['coef']:+.2f} (p={mp_c['pval']:.4f})")

except Exception as e:
    print(f"  Reddit event study failed: {e}")
    all_results["event_study_reddit_spring_bw14"] = {"error": str(e)}


# ====================================================================
# 8. SUMMARY DIAGNOSIS
# ====================================================================
print("\n" + "=" * 70)
print("8. SUMMARY DIAGNOSIS")
print("=" * 70)

# Collect key p-values
spring_es_pre = all_results["event_study_spring_bw14"]["pre_trend_f_test"]
spring_es_post = all_results["event_study_spring_bw14"]["marginal_post_1_5"]
fall_es_pre = all_results["event_study_fall_bw14"]["pre_trend_f_test"]
fall_es_post = all_results["event_study_fall_bw14"]["marginal_post_1_5"]

spring_baseline = all_results["calendar_controls"]["spring_baseline"]
spring_linear = all_results["calendar_controls"]["spring_linear_trend"]
spring_quad = all_results["calendar_controls"]["spring_quadratic_trend"]

print("\n  Key comparison table:")
print(f"  {'Specification':40s}  {'Coef':>8s}  {'p-val':>8s}  {'Verdict':>15s}")
print("  " + "-" * 75)

specs = [
    ("Spring baseline (no calendar ctrl)", spring_baseline),
    ("Spring + linear trend", spring_linear),
    ("Spring + quadratic trend", spring_quad),
    ("Spring + DOY FE", all_results["calendar_controls"].get("spring_doy_fe", {})),
    ("Spring + weather", all_results["calendar_controls"].get("spring_weather", {})),
    ("Spring + linear + weather", all_results["calendar_controls"].get("spring_linear_weather", {})),
]
for label, res in specs:
    if isinstance(res, dict) and "coef" in res:
        sig = "***" if res["pval"] < 0.01 else "**" if res["pval"] < 0.05 else "*" if res["pval"] < 0.10 else "n.s."
        verdict = "SIGNIFICANT" if res["pval"] < 0.10 else "DISAPPEARS"
        print(f"  {label:40s}  {res['coef']:+8.2f}  {res['pval']:8.4f}  {verdict:>15s} {sig}")
    else:
        print(f"  {label:40s}  {'N/A':>8s}  {'N/A':>8s}")

print(f"\n  Event study pre-trend tests:")
for season, pt, mp in [("Spring", spring_es_pre, spring_es_post),
                         ("Fall", fall_es_pre, fall_es_post)]:
    if pt and "f_stat" in pt:
        pt_verdict = "PASS" if pt["pval"] > 0.10 else "FAIL"
        print(f"    {season}: Pre-trend F={pt['f_stat']:.3f}, p={pt['pval']:.4f} [{pt_verdict}]")
        if mp:
            sig = "*" if mp["pval"] < 0.10 else "n.s."
            print(f"    {season}: Post +1 to +5 sum = {mp['coef']:+.2f} (p={mp['pval']:.4f}) {sig}")

# Overall assessment
print("\n  Overall assessment:")

spring_survives_linear = spring_linear["pval"] < 0.10 if isinstance(spring_linear, dict) else False
spring_survives_quad = spring_quad["pval"] < 0.10 if isinstance(spring_quad, dict) else False
spring_es_pretrend_ok = (spring_es_pre is not None and "f_stat" in spring_es_pre
                          and spring_es_pre["pval"] > 0.10)
fall_es_pretrend_ok = (fall_es_pre is not None and "f_stat" in fall_es_pre
                        and fall_es_pre["pval"] > 0.10)
fall_significant = fall_es_post is not None and fall_es_post["pval"] < 0.10

diagnosis = {
    "spring_survives_linear_trend": spring_survives_linear,
    "spring_survives_quadratic_trend": spring_survives_quad,
    "spring_event_study_pretrend_pass": spring_es_pretrend_ok,
    "fall_event_study_pretrend_pass": fall_es_pretrend_ok,
    "fall_effect_significant": fall_significant,
    "spring_pretrend_pval": spring_es_pre["pval"] if spring_es_pre and "f_stat" in spring_es_pre else None,
    "fall_pretrend_pval": fall_es_pre["pval"] if fall_es_pre and "f_stat" in fall_es_pre else None,
    "spring_post_marginal_pval": spring_es_post["pval"] if spring_es_post else None,
    "fall_post_marginal_pval": fall_es_post["pval"] if fall_es_post else None,
}

print(f"    Spring survives linear trend: {'YES' if spring_survives_linear else 'NO'} (p={spring_linear.get('pval', 'N/A')})")
print(f"    Spring survives quadratic trend: {'YES' if spring_survives_quad else 'NO'} (p={spring_quad.get('pval', 'N/A')})")
print(f"    Spring event study pre-trend pass: {'YES' if spring_es_pretrend_ok else 'NO'}")
print(f"    Fall event study pre-trend pass: {'YES' if fall_es_pretrend_ok else 'NO'}")
print(f"    Fall effect significant: {'YES' if fall_significant else 'NO'}")

if spring_survives_linear and spring_es_pretrend_ok:
    diagnosis["verdict"] = ("SUPPORTIVE: Spring DST effect survives conservative linear trend control "
                            "and event study shows no pre-trend. Combined with fall verification, "
                            "this provides evidence for a causal DST effect on crashes.")
elif spring_es_pretrend_ok and not spring_survives_linear:
    diagnosis["verdict"] = ("MIXED: Event study pre-trend is clean, but the DiD estimate is sensitive "
                            "to linear calendar controls. This suggests the bw=14 window captures some "
                            "seasonal trend. The event study daily coefficients may be more credible "
                            "than the aggregated DiD.")
elif not spring_es_pretrend_ok:
    diagnosis["verdict"] = ("CONCERNING: Pre-trends are detected in the event study, indicating "
                            "systematic differences before DST. This undermines causal interpretation.")
else:
    diagnosis["verdict"] = ("INCONCLUSIVE: Results are sensitive to specification choices.")

print(f"\n    VERDICT: {diagnosis['verdict']}")

all_results["diagnosis"] = diagnosis


# ====================================================================
# SAVE RESULTS
# ====================================================================
output_path = RESULTS_DIR / "round4_reidentification.json"
with open(output_path, "w") as f:
    json.dump(all_results, f, indent=2, default=str)

# Also save event study coefficients as CSV for easy plotting
es_csv_rows = []
for dc in all_results["event_study_spring_bw14"]["daily_coefs"]:
    es_csv_rows.append({
        "day": dc["day"],
        "coef": dc["coef"],
        "se": dc["se"],
        "ci_l": dc["ci_l"],
        "ci_u": dc["ci_u"],
        "is_ref": dc["is_ref"],
    })
es_df = pd.DataFrame(es_csv_rows)
es_csv_path = RESULTS_DIR / "round4_event_study.csv"
es_df.to_csv(es_csv_path, index=False)

# Also save fall event study CSV
fall_csv_rows = []
for dc in all_results["event_study_fall_bw14"]["daily_coefs"]:
    fall_csv_rows.append({
        "day": dc["day"],
        "coef": dc["coef"],
        "se": dc["se"],
        "ci_l": dc["ci_l"],
        "ci_u": dc["ci_u"],
        "is_ref": dc["is_ref"],
    })
fall_es_df = pd.DataFrame(fall_csv_rows)
fall_csv_path = RESULTS_DIR / "round4_event_study_fall.csv"
fall_es_df.to_csv(fall_csv_path, index=False)

print(f"\n\nAll results saved to {output_path}")
print(f"Spring event study coefficients saved to {es_csv_path}")
print(f"Fall event study coefficients saved to {fall_csv_path}")
print("\n" + "=" * 70)
print("DONE")
print("=" * 70)
