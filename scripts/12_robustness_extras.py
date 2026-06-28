"""
Additional robustness checks for AAP submission:
1. Placebo test: fake DST dates (shifted ±2 weeks)
2. Weekend placebo: DST should not affect weekends
3. Wild cluster bootstrap for small-cluster inference
4. Day-of-week heterogeneity
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
import json, calendar
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"

# ========== LOAD 3-CITY CRASH DATA ==========
print("Loading crash data (3 cities)...")

nyc = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                   usecols=["crash_date","crash_time"])
nyc["date"] = pd.to_datetime(nyc["crash_date"], errors="coerce").dt.normalize()
nyc["hour"] = pd.to_numeric(nyc["crash_time"].str.split(":").str[0], errors="coerce")
nyc = nyc.dropna(subset=["date"])
nyc["city"] = "nyc"

chi = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                   usecols=["crash_date","crash_hour"])
chi["date"] = pd.to_datetime(chi["crash_date"], errors="coerce").dt.normalize()
chi["hour"] = pd.to_numeric(chi["crash_hour"], errors="coerce")
chi = chi.dropna(subset=["date"])
chi["city"] = "chicago"

la = pd.read_csv(BASE_DIR / "data/crashes/la_crashes.csv", low_memory=False)
la["date"] = pd.to_datetime(la["date_occ"], errors="coerce").dt.normalize()
la["hour"] = pd.to_numeric(la["time_occ"].astype(str).str[:2], errors="coerce")
la = la.dropna(subset=["date"])
la["city"] = "losangeles"

raw = pd.concat([nyc[["date","hour","city"]], chi[["date","hour","city"]], la[["date","hour","city"]]])
print(f"  Total crash records: {len(raw):,}")

# Aggregate to city-day
daily = raw.groupby(["date","city"]).agg(total=("hour","count")).reset_index()
am = raw[(raw["hour"]>=6)&(raw["hour"]<10)].groupby(["date","city"]).size().reset_index(name="am")
pm = raw[(raw["hour"]>=16)&(raw["hour"]<19)].groupby(["date","city"]).size().reset_index(name="pm")
daily = daily.merge(am, on=["date","city"], how="left").merge(pm, on=["date","city"], how="left")
daily["am"] = daily["am"].fillna(0).astype(int)
daily["pm"] = daily["pm"].fillna(0).astype(int)

# Real DST dates
def get_dst():
    events = []
    for year in range(2012, 2026):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6]!=0]
        spring = datetime(year, 3, sundays[1])
        nov_cal = calendar.monthcalendar(year, 11)
        sundays_n = [w[6] for w in nov_cal if w[6]!=0]
        fall = datetime(year, 11, sundays_n[0])
        events.append({"date":spring,"type":"spring","year":year})
        events.append({"date":fall,"type":"fall","year":year})
    return events

def build_panel(dst_events, bw=14, weekdays_only=True):
    """Build analysis panel for given DST events."""
    rows = []
    for ev in dst_events:
        for delta in range(-bw, bw+1):
            d = ev["date"]+timedelta(days=delta)
            for city in ["nyc","chicago","losangeles"]:
                dd = daily[(daily["date"]==pd.Timestamp(d))&(daily["city"]==city)]
                if len(dd) == 0:
                    continue
                row = dd.iloc[0]
                dow = pd.Timestamp(d).dayofweek
                rows.append({
                    "date": d, "city": city,
                    "dst_type": ev["type"], "dst_year": ev["year"],
                    "days_from_dst": delta,
                    "post": 1 if 1 <= delta <= 5 else 0,
                    "dow": dow, "is_weekend": int(dow >= 5),
                    "total_crashes": row["total"],
                    "am_crashes": row["am"],
                    "pm_crashes": row["pm"],
                    "city_year": f"{city}_{ev['year']}"
                })
    panel = pd.DataFrame(rows)
    if weekdays_only:
        panel = panel[panel["is_weekend"] == 0]
    return panel

def run_did(panel, outcome="total_crashes", cluster_var="city_year"):
    """Run DiD regression with clustered SEs."""
    dummies_dow = pd.get_dummies(panel["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe = pd.get_dummies(panel["city_year"], prefix="fe", drop_first=True, dtype=float)
    X = pd.concat([panel[["post"]].reset_index(drop=True),
                    dummies_dow.reset_index(drop=True),
                    dummies_fe.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    y = panel[outcome].values
    groups = panel[cluster_var].values

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': groups})
    return {
        "coef": model.params["post"],
        "se": model.bse["post"],
        "pval": model.pvalues["post"],
        "n": len(panel),
        "k": len(panel[cluster_var].unique())
    }

# Build real panel
real_dst = get_dst()
spring_events = [e for e in real_dst if e["type"] == "spring"]
panel_spring = build_panel(spring_events, bw=14, weekdays_only=True)
print(f"\nReal spring panel: {len(panel_spring)} obs")

# Real result for comparison
real_result = run_did(panel_spring)
print(f"Real spring total crashes: coef={real_result['coef']:+.2f}, p={real_result['pval']:.4f}")

results = {"real": real_result}

# ═══════════════════════════════════════════════════════
# 1. PLACEBO TEST: Fake DST dates (shifted ±2 weeks)
# ═══════════════════════════════════════════════════════
print("\n" + "="*60)
print("1. PLACEBO TEST: Fake DST dates")
print("="*60)

placebo_results = {}
for shift in [-14, -7, 7, 14]:
    fake_events = [{"date": e["date"]+timedelta(days=shift), "type": e["type"], "year": e["year"]}
                   for e in spring_events]
    fake_panel = build_panel(fake_events, bw=14, weekdays_only=True)
    if len(fake_panel) > 0:
        res = run_did(fake_panel)
        placebo_results[f"shift_{shift:+d}"] = res
        sig = "**" if res["pval"]<0.05 else "*" if res["pval"]<0.10 else ""
        print(f"  Shift {shift:+d} days: coef={res['coef']:+.2f}, p={res['pval']:.3f} {sig}")

results["placebo_fake_dates"] = placebo_results

# ═══════════════════════════════════════════════════════
# 2. WEEKEND PLACEBO: DST should NOT affect weekends
# ═══════════════════════════════════════════════════════
print("\n" + "="*60)
print("2. WEEKEND PLACEBO")
print("="*60)

# Build weekend-only panel
panel_weekend = build_panel(spring_events, bw=14, weekdays_only=False)
panel_weekend = panel_weekend[panel_weekend["is_weekend"] == 1]
# For weekends, "post" = first weekend after DST (days 6-7 = Sat-Sun)
panel_weekend["post"] = ((panel_weekend["days_from_dst"] >= 6) &
                          (panel_weekend["days_from_dst"] <= 7)).astype(int)

if len(panel_weekend) > 20:
    weekend_result = run_did(panel_weekend)
    print(f"  Weekend total crashes: coef={weekend_result['coef']:+.2f}, p={weekend_result['pval']:.3f}")
    results["placebo_weekend"] = weekend_result
else:
    print("  Insufficient weekend observations")

# ═══════════════════════════════════════════════════════
# 3. WILD CLUSTER BOOTSTRAP
# ═══════════════════════════════════════════════════════
print("\n" + "="*60)
print("3. WILD CLUSTER BOOTSTRAP (Rademacher weights)")
print("="*60)

np.random.seed(42)
n_boot = 999

panel = panel_spring.copy()
dummies_dow = pd.get_dummies(panel["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_fe = pd.get_dummies(panel["city_year"], prefix="fe", drop_first=True, dtype=float)
X = pd.concat([panel[["post"]].reset_index(drop=True),
                dummies_dow.reset_index(drop=True),
                dummies_fe.reset_index(drop=True)], axis=1)
X = sm.add_constant(X)
y = panel["total_crashes"].values
clusters = panel["city_year"].values
unique_clusters = np.unique(clusters)

# Restricted model (under H0: beta_post = 0)
X_r = X.drop(columns=["post"])
model_r = sm.OLS(y, X_r).fit()
resid_r = model_r.resid
y_hat_r = model_r.fittedvalues

# Unrestricted model
model_u = sm.OLS(y, X).fit()
t_obs = model_u.tvalues["post"]

# Bootstrap
boot_t = np.zeros(n_boot)
for b in range(n_boot):
    # Rademacher weights: +1 or -1 per cluster
    weights = np.ones(len(y))
    for cl in unique_clusters:
        mask = clusters == cl
        w = np.random.choice([-1, 1])
        weights[mask] = w

    y_boot = y_hat_r + resid_r * weights
    try:
        model_b = sm.OLS(y_boot, X).fit(cov_type='cluster', cov_kwds={'groups': clusters})
        boot_t[b] = model_b.tvalues["post"]
    except:
        boot_t[b] = 0

# Two-sided p-value
wcb_pval = np.mean(np.abs(boot_t) >= np.abs(t_obs))
print(f"  Observed t-stat: {t_obs:.3f}")
print(f"  WCB p-value ({n_boot} replications): {wcb_pval:.4f}")
print(f"  Original clustered p-value: {real_result['pval']:.4f}")

results["wild_cluster_bootstrap"] = {
    "t_obs": float(t_obs),
    "wcb_pval": float(wcb_pval),
    "original_pval": float(real_result["pval"]),
    "n_boot": n_boot
}

# ═══════════════════════════════════════════════════════
# 4. DAY-OF-WEEK HETEROGENEITY
# ═══════════════════════════════════════════════════════
print("\n" + "="*60)
print("4. DAY-OF-WEEK HETEROGENEITY (Mon-Fri after spring DST)")
print("="*60)

dow_results = {}
dow_names = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday"}

for dow_val, dow_name in dow_names.items():
    # "post" for specific day: is this day of week in the first post-DST week?
    p = panel_spring.copy()
    p["post_dow"] = ((p["days_from_dst"] >= 1) & (p["days_from_dst"] <= 5) & (p["dow"] == dow_val)).astype(int)

    dummies_dow_d = pd.get_dummies(p["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe_d = pd.get_dummies(p["city_year"], prefix="fe", drop_first=True, dtype=float)
    X_d = pd.concat([p[["post_dow"]].reset_index(drop=True),
                      dummies_dow_d.reset_index(drop=True),
                      dummies_fe_d.reset_index(drop=True)], axis=1)
    X_d = sm.add_constant(X_d)
    model_d = sm.OLS(p["total_crashes"].values, X_d).fit(
        cov_type='cluster', cov_kwds={'groups': p["city_year"].values})

    res = {
        "coef": float(model_d.params["post_dow"]),
        "se": float(model_d.bse["post_dow"]),
        "pval": float(model_d.pvalues["post_dow"])
    }
    dow_results[dow_name] = res
    sig = "**" if res["pval"]<0.05 else "*" if res["pval"]<0.10 else ""
    print(f"  {dow_name}: coef={res['coef']:+.1f}, p={res['pval']:.3f} {sig}")

results["dow_heterogeneity"] = dow_results

# ═══════════════════════════════════════════════════════
# SAVE RESULTS
# ═══════════════════════════════════════════════════════
with open(RESULTS_DIR / "robustness_extras.json", "w") as f:
    json.dump(results, f, indent=2, default=str)

print(f"\nAll results saved to {RESULTS_DIR / 'robustness_extras.json'}")
print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"  Real spring effect: coef={real_result['coef']:+.2f}, p={real_result['pval']:.4f}")
print(f"  Placebo (fake dates): all p > 0.10? {all(v['pval']>0.10 for v in placebo_results.values())}")
print(f"  Weekend placebo: p = {results.get('placebo_weekend',{}).get('pval','N/A')}")
print(f"  Wild cluster bootstrap p: {wcb_pval:.4f}")
print(f"  Strongest day: {max(dow_results, key=lambda k: abs(dow_results[k]['coef']))}")
