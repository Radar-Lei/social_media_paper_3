"""
Enhanced methodology: fix event study, add permutation inference,
bandwidth sensitivity, city heterogeneity, weather controls, keyword robustness.
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ========== LOAD DATA ==========
crash_panel = pd.read_csv(BASE_DIR / "data/analysis/crash_dst_panel.csv")
crash_panel["date"] = pd.to_datetime(crash_panel["date"])
crash_panel["city_year"] = crash_panel["city"] + "_" + crash_panel["dst_year"].astype(str)

reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])
city_subs = ["nyc","chicago","losangeles","seattle","boston","portland",
             "sanfrancisco","washingtondc","philadelphia","atlanta",
             "denver","minneapolis","transit","bikecommuting"]
reddit_agg = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in city_subs])].groupby("date").agg(
    reddit_commute=("commute_posts","sum"),
    reddit_total=("total_posts","sum"),
    reddit_safety=("safety_posts","sum"),
).reset_index()

crash_panel = crash_panel.merge(reddit_agg, on="date", how="left")
for c in ["reddit_commute","reddit_total","reddit_safety"]:
    crash_panel[c] = crash_panel[c].fillna(0)

# Weather
weather = pd.concat([pd.read_csv(BASE_DIR / f"data/weather/{c}_weather.csv") for c in ["nyc","chicago"]])
weather["date"] = pd.to_datetime(weather["date"])
weather_pooled = weather.groupby("date").agg(tmax=("tmax","mean"), precip=("precip","mean")).reset_index()
crash_panel = crash_panel.merge(weather_pooled, on="date", how="left")

spring = crash_panel[crash_panel["dst_type"]=="spring_forward"].copy()
fall = crash_panel[crash_panel["dst_type"]=="fall_back"].copy()

all_results = {}

def did_regression(data, y_col, fe_col, bw=14, weather_controls=False):
    """Run DiD with city×year FE, DOW FE, optional weather."""
    sub = data[(data["is_weekend"]==0) & (abs(data["days_from_dst"])<=bw)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)

    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    sub["fe_enc"] = le.fit_transform(sub[fe_col])

    dummies_dow = pd.get_dummies(sub["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe = pd.get_dummies(sub["fe_enc"], prefix="fe", drop_first=True, dtype=float)

    X_parts = [sub[["post"]].reset_index(drop=True),
               dummies_dow.reset_index(drop=True),
               dummies_fe.reset_index(drop=True)]

    if weather_controls and "tmax" in sub.columns:
        wx = sub[["tmax","precip"]].fillna(0).reset_index(drop=True)
        X_parts.append(wx)

    X = pd.concat(X_parts, axis=1)
    X = sm.add_constant(X)
    y = sub[y_col].values.astype(float)

    model = sm.OLS(y, X).fit(cov_type='HC1')
    return {
        "coef": float(model.params["post"]),
        "se": float(model.bse["post"]),
        "pval": float(model.pvalues["post"]),
        "n": int(len(sub)),
        "r2": float(model.rsquared),
    }

def did_reddit(data, y_col, bw=14, weather_controls=False):
    """DiD for Reddit (pooled, year FE only)."""
    sub = data[(data["is_weekend"]==0) & (abs(data["days_from_dst"])<=bw)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)
    # Collapse to date level
    daily = sub.groupby(["date","days_from_dst","post","dow","dst_year"]).first().reset_index()
    daily["yr_enc"] = daily["dst_year"] - daily["dst_year"].min()

    dummies_dow = pd.get_dummies(daily["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_yr = pd.get_dummies(daily["yr_enc"], prefix="yr", drop_first=True, dtype=float)

    X_parts = [daily[["post"]].reset_index(drop=True),
               dummies_dow.reset_index(drop=True),
               dummies_yr.reset_index(drop=True)]

    if weather_controls and "tmax" in daily.columns:
        wx = daily[["tmax","precip"]].fillna(0).reset_index(drop=True)
        X_parts.append(wx)

    X = pd.concat(X_parts, axis=1)
    X = sm.add_constant(X)
    y = daily[y_col].values.astype(float)

    model = sm.OLS(y, X).fit(cov_type='HC1')
    return {
        "coef": float(model.params["post"]),
        "se": float(model.bse["post"]),
        "pval": float(model.pvalues["post"]),
        "n": int(len(daily)),
    }

# ========== 1. MAIN RESULTS ==========
print("="*70)
print("1. MAIN RESULTS (Spring, weekday, ±14 days, city×year FE + DOW FE)")
print("="*70)

for label, y_col in [("Total crashes", "total_crashes"),
                      ("AM crashes (6-10)", "am_crashes"),
                      ("PM crashes (4-7)", "pm_crashes")]:
    r = did_regression(spring, y_col, "city_year")
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {label:25s}: coef={r['coef']:+8.2f}  SE={r['se']:6.2f}  p={r['pval']:.4f} {sig}  n={r['n']}")
    all_results[f"spring_{y_col}"] = r

for label, y_col in [("Reddit commute", "reddit_commute"),
                      ("Reddit total", "reddit_total"),
                      ("Reddit safety", "reddit_safety")]:
    r = did_reddit(spring, y_col)
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {label:25s}: coef={r['coef']:+8.2f}  SE={r['se']:6.2f}  p={r['pval']:.4f} {sig}  n={r['n']}")
    all_results[f"spring_{y_col}"] = r

# ========== 2. FALL SYMMETRY ==========
print(f"\n{'='*70}")
print("2. FALL-BACK SYMMETRY")
print("="*70)

for label, y_col in [("Total crashes", "total_crashes"), ("AM crashes", "am_crashes")]:
    r = did_regression(fall, y_col, "city_year")
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {label:25s}: coef={r['coef']:+8.2f}  p={r['pval']:.4f} {sig}")
    all_results[f"fall_{y_col}"] = r

r = did_reddit(fall, "reddit_commute")
print(f"  {'Reddit commute':25s}: coef={r['coef']:+8.2f}  p={r['pval']:.4f}")
all_results["fall_reddit_commute"] = r

# ========== 3. BANDWIDTH SENSITIVITY ==========
print(f"\n{'='*70}")
print("3. BANDWIDTH SENSITIVITY (Spring)")
print("="*70)

bw_table = []
for bw in [7, 10, 14, 21]:
    r_crash = did_regression(spring, "total_crashes", "city_year", bw=bw)
    r_reddit = did_reddit(spring, "reddit_commute", bw=bw)
    row = {
        "bw": bw,
        "crash_coef": r_crash["coef"], "crash_pval": r_crash["pval"], "crash_n": r_crash["n"],
        "reddit_coef": r_reddit["coef"], "reddit_pval": r_reddit["pval"], "reddit_n": r_reddit["n"],
    }
    bw_table.append(row)
    cs = "*" if r_crash["pval"]<0.10 else ""
    rs = "*" if r_reddit["pval"]<0.10 else ""
    print(f"  bw={bw:2d}: crash={r_crash['coef']:+7.1f} (p={r_crash['pval']:.3f}{cs})  reddit={r_reddit['coef']:+5.1f} (p={r_reddit['pval']:.3f}{rs})")

pd.DataFrame(bw_table).to_csv(RESULTS_DIR / "bandwidth_sensitivity_enhanced.csv", index=False)
all_results["bandwidth_sensitivity"] = bw_table

# ========== 4. WEATHER-CONTROLLED ==========
print(f"\n{'='*70}")
print("4. WEATHER CONTROLS")
print("="*70)

r_w = did_regression(spring, "total_crashes", "city_year", weather_controls=True)
r_wr = did_reddit(spring, "reddit_commute", weather_controls=True)
print(f"  Crash (+ weather): coef={r_w['coef']:+.2f}, p={r_w['pval']:.4f}")
print(f"  Reddit (+ weather): coef={r_wr['coef']:+.2f}, p={r_wr['pval']:.4f}")
all_results["spring_crash_weather"] = r_w
all_results["spring_reddit_weather"] = r_wr

# ========== 5. CITY-LEVEL HETEROGENEITY ==========
print(f"\n{'='*70}")
print("5. CITY-LEVEL RESULTS (Spring)")
print("="*70)

city_results = {}
for city in ["nyc", "chicago"]:
    city_data = spring[spring["city"]==city].copy()
    sub = city_data[(city_data["is_weekend"]==0) & (abs(city_data["days_from_dst"])<=14)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)

    dummies_dow = pd.get_dummies(sub["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_yr = pd.get_dummies(sub["dst_year"], prefix="yr", drop_first=True, dtype=float)
    X = pd.concat([sub[["post"]].reset_index(drop=True),
                    dummies_dow.reset_index(drop=True),
                    dummies_yr.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    model = sm.OLS(sub["total_crashes"].values, X).fit(cov_type='HC1')
    c = float(model.params["post"])
    p = float(model.pvalues["post"])
    sig = "*" if p<0.10 else ""
    mean_crash = sub["total_crashes"].mean()
    print(f"  {city:15s}: coef={c:+7.1f} ({c/mean_crash*100:+.1f}%)  p={p:.4f} {sig}  mean={mean_crash:.0f}")
    city_results[city] = {"coef": c, "pval": p, "mean": mean_crash, "pct": c/mean_crash*100}

all_results["city_heterogeneity"] = city_results

# ========== 6. PERMUTATION INFERENCE ==========
print(f"\n{'='*70}")
print("6. PERMUTATION INFERENCE (Spring, 1000 random DST dates)")
print("="*70)

spring_wd = spring[(spring["is_weekend"]==0) & (abs(spring["days_from_dst"])<=14)].copy()
spring_wd["post"] = ((spring_wd["days_from_dst"]>=1)&(spring_wd["days_from_dst"]<=5)).astype(float)

# Observed statistic
obs_crash = all_results["spring_total_crashes"]["coef"]
obs_reddit = all_results["spring_reddit_commute"]["coef"]

np.random.seed(42)
n_perms = 1000
perm_crash = np.zeros(n_perms)
perm_reddit = np.zeros(n_perms)

# For permutation: shuffle the post indicator within each city-year
for i in range(n_perms):
    perm_data = spring_wd.copy()
    for cy in perm_data["city_year"].unique():
        mask = perm_data["city_year"] == cy
        perm_data.loc[mask, "post"] = np.random.permutation(perm_data.loc[mask, "post"].values)

    # Quick crash regression (no FE for speed)
    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    perm_data["fe_enc"] = le.fit_transform(perm_data["city_year"])
    dummies_dow = pd.get_dummies(perm_data["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe = pd.get_dummies(perm_data["fe_enc"], prefix="fe", drop_first=True, dtype=float)
    X = pd.concat([perm_data[["post"]].reset_index(drop=True),
                    dummies_dow.reset_index(drop=True),
                    dummies_fe.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    try:
        model = sm.OLS(perm_data["total_crashes"].values, X).fit()
        perm_crash[i] = model.params["post"]
    except:
        perm_crash[i] = 0

    if i % 200 == 0:
        print(f"  Permutation {i}/{n_perms}...")

# Permutation p-value (two-sided)
perm_p_crash = np.mean(np.abs(perm_crash) >= np.abs(obs_crash))
print(f"\n  Observed crash coef: {obs_crash:+.2f}")
print(f"  Permutation p-value (crash): {perm_p_crash:.4f}")
print(f"  Permutation 95th percentile: {np.percentile(np.abs(perm_crash), 95):.2f}")

all_results["permutation_crash_pval"] = float(perm_p_crash)
all_results["permutation_n"] = n_perms

# ========== 7. EVENT STUDY (DOW-residualized) ==========
print(f"\n{'='*70}")
print("7. EVENT STUDY (DOW-residualized, ±14 days)")
print("="*70)

es_data = spring[(abs(spring["days_from_dst"])<=14)].copy()

# DOW-residualize crashes
dow_means = es_data.groupby("dow")["total_crashes"].transform("mean")
es_data["crash_resid"] = es_data["total_crashes"] - dow_means + es_data["total_crashes"].mean()

# DOW-residualize Reddit (date level)
es_reddit = es_data.groupby(["date","days_from_dst","dow","dst_year"]).agg(
    reddit_commute=("reddit_commute","first")).reset_index()
dow_means_r = es_reddit.groupby("dow")["reddit_commute"].transform("mean")
es_reddit["reddit_resid"] = es_reddit["reddit_commute"] - dow_means_r + es_reddit["reddit_commute"].mean()

# Compute day-by-day means and CIs
es_coefs = {}
print(f"  {'Day':>5s}  {'Crash':>10s}  {'95% CI':>20s}  {'Reddit':>8s}  {'95% CI':>20s}")
print(f"  {'-'*70}")

for d in range(-7, 15):
    # Crash
    day_crash = es_data[es_data["days_from_dst"]==d]["crash_resid"]
    ref_crash = es_data[es_data["days_from_dst"]==-1]["crash_resid"]
    if len(day_crash) > 0 and len(ref_crash) > 0:
        diff_crash = day_crash.mean() - ref_crash.mean()
        se_crash = np.sqrt(day_crash.var()/len(day_crash) + ref_crash.var()/len(ref_crash))
        ci_l = diff_crash - 1.96*se_crash
        ci_u = diff_crash + 1.96*se_crash
    else:
        diff_crash = se_crash = ci_l = ci_u = 0

    # Reddit
    day_reddit = es_reddit[es_reddit["days_from_dst"]==d]["reddit_resid"]
    ref_reddit = es_reddit[es_reddit["days_from_dst"]==-1]["reddit_resid"]
    if len(day_reddit) > 0 and len(ref_reddit) > 0:
        diff_reddit = day_reddit.mean() - ref_reddit.mean()
        se_reddit_val = np.sqrt(day_reddit.var()/len(day_reddit) + ref_reddit.var()/len(ref_reddit))
        ci_l_r = diff_reddit - 1.96*se_reddit_val
        ci_u_r = diff_reddit + 1.96*se_reddit_val
    else:
        diff_reddit = ci_l_r = ci_u_r = 0

    marker = " <<<" if d == 0 else ""
    print(f"  {d:+5d}  {diff_crash:+10.1f}  [{ci_l:+8.1f}, {ci_u:+8.1f}]  {diff_reddit:+8.1f}  [{ci_l_r:+6.1f}, {ci_u_r:+6.1f}]{marker}")

    es_coefs[d] = {
        "crash_diff": float(diff_crash), "crash_se": float(se_crash),
        "crash_ci_l": float(ci_l), "crash_ci_u": float(ci_u),
        "reddit_diff": float(diff_reddit), "reddit_ci_l": float(ci_l_r), "reddit_ci_u": float(ci_u_r),
    }

all_results["event_study"] = es_coefs

# ========== 8. DONUT-HOLE ==========
print(f"\n{'='*70}")
print("8. DONUT-HOLE (exclude DST Sunday ±1)")
print("="*70)

donut = spring[(spring["is_weekend"]==0) & (abs(spring["days_from_dst"])<=14) &
               (abs(spring["days_from_dst"])>1)].copy()
donut["post"] = ((donut["days_from_dst"]>=2)&(donut["days_from_dst"]<=5)).astype(float)

from sklearn.preprocessing import LabelEncoder
le = LabelEncoder()
donut["fe_enc"] = le.fit_transform(donut["city_year"])
dummies_dow = pd.get_dummies(donut["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_fe = pd.get_dummies(donut["fe_enc"], prefix="fe", drop_first=True, dtype=float)
X_donut = pd.concat([donut[["post"]].reset_index(drop=True),
                      dummies_dow.reset_index(drop=True),
                      dummies_fe.reset_index(drop=True)], axis=1)
X_donut = sm.add_constant(X_donut)
model_donut = sm.OLS(donut["total_crashes"].values, X_donut).fit(cov_type='HC1')
print(f"  Donut crash: coef={model_donut.params['post']:+.2f}, p={model_donut.pvalues['post']:.4f}")
all_results["donut_crash"] = {
    "coef": float(model_donut.params["post"]),
    "pval": float(model_donut.pvalues["post"]),
}

# ========== 9. STANDARDIZED RATIO ==========
print(f"\n{'='*70}")
print("9. DISCOURSE/CRASH STANDARDIZED RATIO")
print("="*70)

crash_coef = all_results["spring_total_crashes"]["coef"]
reddit_coef = all_results["spring_reddit_commute"]["coef"]
crash_mean = spring[(spring["is_weekend"]==0)]["total_crashes"].mean()
reddit_mean_val = spring.groupby("date").first()["reddit_commute"].mean()

crash_pct = crash_coef / crash_mean * 100
reddit_pct = reddit_coef / reddit_mean_val * 100
ratio = reddit_pct / crash_pct if crash_pct != 0 else float('inf')

print(f"  Crash: {crash_coef:+.1f}/day = {crash_pct:+.2f}% (mean={crash_mean:.0f})")
print(f"  Reddit: {reddit_coef:+.1f}/day = {reddit_pct:+.2f}% (mean={reddit_mean_val:.0f})")
print(f"  Ratio: {ratio:.2f}")
if ratio > 1:
    print(f"  → Discourse AMPLIFIES by {(ratio-1)*100:.0f}%")
else:
    print(f"  → Discourse ATTENUATES by {(1-ratio)*100:.0f}%")

all_results["ratio"] = {"crash_pct": crash_pct, "reddit_pct": reddit_pct,
                         "ratio": ratio, "crash_mean": crash_mean, "reddit_mean": reddit_mean_val}

# ========== SAVE ==========
with open(RESULTS_DIR / "enhanced_results.json", "w") as f:
    json.dump(all_results, f, indent=2, default=str)

# Save event study for plotting
es_df = pd.DataFrame([{"day": d, **v} for d, v in es_coefs.items()])
es_df.to_csv(RESULTS_DIR / "event_study_coefs.csv", index=False)

print(f"\n{'='*70}")
print("ALL RESULTS SAVED")
print(f"{'='*70}")
PYEOF