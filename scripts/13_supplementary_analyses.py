"""
Supplementary analyses for Round 1 reviewer fixes:
1. Formal Reddit asymmetry test (Spring×Post interaction for discourse)
2. Leave-one-city-out analysis
3. Crash severity stratification (injury vs. PDO)
4. Poisson/Quasi-Poisson robustness
5. Randomization inference (permutation test)
6. Subreddit-level panel for Reddit
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.genmod.generalized_linear_model import GLM
from statsmodels.genmod import families
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# ========== LOAD DATA ==========
print("Loading data...")
crash_panel = pd.read_csv(BASE_DIR / "data/analysis/crash_dst_panel.csv")
crash_panel["date"] = pd.to_datetime(crash_panel["date"])
crash_panel["city_year"] = crash_panel["city"] + "_" + crash_panel["dst_year"].astype(str)

reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])

# Weather
weather_files = list((BASE_DIR / "data/weather").glob("*.csv"))
weather_all = pd.concat([pd.read_csv(f) for f in weather_files])
weather_all["date"] = pd.to_datetime(weather_all["date"])
weather_pooled = weather_all.groupby("date").agg(tmax=("tmax","mean"), precip=("precip","mean")).reset_index()

# Merge Reddit aggregated
city_subs = ["nyc","chicago","losangeles","seattle","boston","portland",
             "sanfrancisco","washingtondc","philadelphia","atlanta",
             "denver","minneapolis","transit","bikecommuting"]
reddit_agg = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in city_subs])].groupby("date").agg(
    reddit_commute=("commute_posts","sum"),
    reddit_total=("total_posts","sum"),
    reddit_safety=("safety_posts","sum"),
).reset_index()

crash_panel = crash_panel.merge(reddit_agg, on="date", how="left")
crash_panel = crash_panel.merge(weather_pooled, on="date", how="left")
for c in ["reddit_commute","reddit_total","reddit_safety"]:
    crash_panel[c] = crash_panel[c].fillna(0)

all_results = {}

def prep_did(data, bw=14):
    sub = data[(data["is_weekend"]==0) & (abs(data["days_from_dst"])<=bw)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)
    return sub

# ================================================================
# 1. FORMAL REDDIT ASYMMETRY TEST (Spring×Post interaction)
# ================================================================
print("="*70)
print("1. FORMAL REDDIT ASYMMETRY TEST")
print("="*70)

# Pool spring + fall, add Spring indicator
pooled = crash_panel[(crash_panel["is_weekend"]==0) & (abs(crash_panel["days_from_dst"])<=14)].copy()
pooled["post"] = ((pooled["days_from_dst"]>=1)&(pooled["days_from_dst"]<=5)).astype(float)
pooled["spring"] = (pooled["dst_type"]=="spring_forward").astype(float)
pooled["spring_post"] = pooled["spring"] * pooled["post"]

# Collapse to date level for Reddit
reddit_pooled = pooled.groupby(["date","days_from_dst","post","dow","dst_year","dst_type","spring","spring_post"]).agg(
    reddit_commute=("reddit_commute","first"),
).reset_index()

dummies_dow = pd.get_dummies(reddit_pooled["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_yr = pd.get_dummies(reddit_pooled["dst_year"], prefix="yr", drop_first=True, dtype=float)
X = pd.concat([reddit_pooled[["post","spring","spring_post"]].reset_index(drop=True),
               dummies_dow.reset_index(drop=True),
               dummies_yr.reset_index(drop=True)], axis=1)
X = sm.add_constant(X)
y = reddit_pooled["reddit_commute"].values.astype(float)
model_asym = sm.OLS(y, X).fit(cov_type='HC1')

print(f"  Post (fall baseline):    coef={model_asym.params['post']:+.2f}, p={model_asym.pvalues['post']:.4f}")
print(f"  Spring:                  coef={model_asym.params['spring']:+.2f}, p={model_asym.pvalues['spring']:.4f}")
print(f"  Spring×Post (asymmetry): coef={model_asym.params['spring_post']:+.2f}, p={model_asym.pvalues['spring_post']:.4f}")

all_results["reddit_asymmetry_test"] = {
    "post_coef": float(model_asym.params['post']),
    "post_pval": float(model_asym.pvalues['post']),
    "spring_coef": float(model_asym.params['spring']),
    "spring_pval": float(model_asym.pvalues['spring']),
    "spring_post_coef": float(model_asym.params['spring_post']),
    "spring_post_pval": float(model_asym.pvalues['spring_post']),
    "n": int(len(reddit_pooled)),
}

# Also do for crash outcomes
print("\n  Crash interaction test:")
dummies_dow_c = pd.get_dummies(pooled["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_cy = pd.get_dummies(pooled["city_year"], prefix="cy", drop_first=True, dtype=float)
X_c = pd.concat([pooled[["post","spring","spring_post"]].reset_index(drop=True),
                 dummies_dow_c.reset_index(drop=True),
                 dummies_cy.reset_index(drop=True)], axis=1)
X_c = sm.add_constant(X_c)
y_c = pooled["total_crashes"].values.astype(float)
model_crash_int = sm.OLS(y_c, X_c).fit(cov_type='HC1')

print(f"  Post (fall baseline):    coef={model_crash_int.params['post']:+.2f}, p={model_crash_int.pvalues['post']:.4f}")
print(f"  Spring×Post (crash):     coef={model_crash_int.params['spring_post']:+.2f}, p={model_crash_int.pvalues['spring_post']:.4f}")

all_results["crash_interaction_test"] = {
    "post_coef": float(model_crash_int.params['post']),
    "post_pval": float(model_crash_int.pvalues['post']),
    "spring_post_coef": float(model_crash_int.params['spring_post']),
    "spring_post_pval": float(model_crash_int.pvalues['spring_post']),
}

# ================================================================
# 2. LEAVE-ONE-CITY-OUT
# ================================================================
print(f"\n{'='*70}")
print("2. LEAVE-ONE-CITY-OUT (Spring)")
print("="*70)

spring = crash_panel[crash_panel["dst_type"]=="spring_forward"].copy()
fall = crash_panel[crash_panel["dst_type"]=="fall_back"].copy()

loo_results = {}
for drop_city in ["nyc", "chicago", "losangeles"]:
    sub = prep_did(spring[spring["city"]!=drop_city])
    sub["city_year"] = sub["city"] + "_" + sub["dst_year"].astype(str)
    dummies_dow = pd.get_dummies(sub["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_cy = pd.get_dummies(sub["city_year"], prefix="cy", drop_first=True, dtype=float)
    X = pd.concat([sub[["post"]].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_cy.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    model = sm.OLS(sub["total_crashes"].values.astype(float), X).fit(cov_type='HC1')
    coef = float(model.params['post'])
    pval = float(model.pvalues['post'])
    mean_crash = sub["total_crashes"].mean()
    sig = "***" if pval<0.01 else "**" if pval<0.05 else "*" if pval<0.10 else ""
    print(f"  Drop {drop_city:12s}: coef={coef:+8.2f} ({coef/mean_crash*100:+.1f}%) p={pval:.4f} {sig}")
    loo_results[f"drop_{drop_city}"] = {"coef": coef, "pval": pval, "pct": coef/mean_crash*100}

all_results["leave_one_out"] = loo_results

# ================================================================
# 3. CRASH SEVERITY STRATIFICATION
# ================================================================
print(f"\n{'='*70}")
print("3. CRASH SEVERITY STRATIFICATION (Spring)")
print("="*70)

# injuries and fatalities columns exist in crash_dst_panel
spring_wd = prep_did(spring)

# Injury crashes vs PDO (property damage only)
spring_wd["injury_crashes"] = spring_wd["injuries"].clip(lower=0)
spring_wd["pdo_crashes"] = spring_wd["total_crashes"] - spring_wd["injury_crashes"]

for label, y_col in [("Injury crashes", "injury_crashes"), ("PDO crashes", "pdo_crashes"),
                      ("Total crashes", "total_crashes")]:
    dummies_dow = pd.get_dummies(spring_wd["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_cy = pd.get_dummies(spring_wd["city_year"], prefix="cy", drop_first=True, dtype=float)
    X = pd.concat([spring_wd[["post"]].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_cy.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    model = sm.OLS(spring_wd[y_col].values.astype(float), X).fit(cov_type='HC1')
    coef = float(model.params['post'])
    pval = float(model.pvalues['post'])
    mean_val = spring_wd[y_col].mean()
    sig = "***" if pval<0.01 else "**" if pval<0.05 else "*" if pval<0.10 else ""
    print(f"  {label:20s}: coef={coef:+8.2f} ({coef/mean_val*100 if mean_val else 0:+.1f}%) p={pval:.4f} {sig}  mean={mean_val:.1f}")
    all_results[f"severity_{y_col}"] = {"coef": coef, "pval": pval, "pct": coef/mean_val*100 if mean_val else 0, "mean": mean_val}

# ================================================================
# 4. POISSON/QUASI-POISSON ROBUSTNESS
# ================================================================
print(f"\n{'='*70}")
print("4. POISSON ROBUSTNESS (Spring)")
print("="*70)

spring_wd_p = prep_did(spring)
dummies_dow = pd.get_dummies(spring_wd_p["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_cy = pd.get_dummies(spring_wd_p["city_year"], prefix="cy", drop_first=True, dtype=float)
X_p = pd.concat([spring_wd_p[["post"]].reset_index(drop=True),
                 dummies_dow.reset_index(drop=True),
                 dummies_cy.reset_index(drop=True)], axis=1)
X_p = sm.add_constant(X_p)
y_p = spring_wd_p["total_crashes"].values.astype(float)

# Quasi-Poisson (Poisson with scale parameter)
try:
    poisson_model = GLM(y_p, X_p, family=families.Poisson()).fit(scale='X2')
    irr = np.exp(poisson_model.params['post'])
    pval_p = float(poisson_model.pvalues['post'])
    print(f"  Quasi-Poisson: IRR={irr:.4f} ({(irr-1)*100:+.2f}%), p={pval_p:.4f}")
    all_results["poisson_crash"] = {"IRR": float(irr), "pct": float((irr-1)*100), "pval": pval_p}
except Exception as e:
    print(f"  Quasi-Poisson failed: {e}")

# Reddit Poisson
reddit_pooled_spring = pooled[pooled["dst_type"]=="spring_forward"].groupby(
    ["date","days_from_dst","post","dow","dst_year"]).agg(
    reddit_commute=("reddit_commute","first")).reset_index()

dummies_dow_r = pd.get_dummies(reddit_pooled_spring["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_yr_r = pd.get_dummies(reddit_pooled_spring["dst_year"], prefix="yr", drop_first=True, dtype=float)
X_r = pd.concat([reddit_pooled_spring[["post"]].reset_index(drop=True),
                 dummies_dow_r.reset_index(drop=True),
                 dummies_yr_r.reset_index(drop=True)], axis=1)
X_r = sm.add_constant(X_r)
y_r = reddit_pooled_spring["reddit_commute"].values.astype(float)

try:
    poisson_reddit = GLM(y_r, X_r, family=families.Poisson()).fit(scale='X2')
    irr_r = np.exp(poisson_reddit.params['post'])
    pval_r = float(poisson_reddit.pvalues['post'])
    print(f"  Reddit Quasi-Poisson: IRR={irr_r:.4f} ({(irr_r-1)*100:+.2f}%), p={pval_r:.4f}")
    all_results["poisson_reddit"] = {"IRR": float(irr_r), "pct": float((irr_r-1)*100), "pval": pval_r}
except Exception as e:
    print(f"  Reddit Quasi-Poisson failed: {e}")

# ================================================================
# 5. RANDOMIZATION INFERENCE (2000 permutations)
# ================================================================
print(f"\n{'='*70}")
print("5. RANDOMIZATION INFERENCE (2000 permutations)")
print("="*70)

spring_wd_ri = prep_did(spring)
# Observed
dummies_dow = pd.get_dummies(spring_wd_ri["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_cy = pd.get_dummies(spring_wd_ri["city_year"], prefix="cy", drop_first=True, dtype=float)
X_obs = pd.concat([spring_wd_ri[["post"]].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_cy.reset_index(drop=True)], axis=1)
X_obs = sm.add_constant(X_obs)
obs_model = sm.OLS(spring_wd_ri["total_crashes"].values.astype(float), X_obs).fit()
obs_coef = obs_model.params['post']
obs_tstat = obs_model.tvalues['post']

np.random.seed(2026)
n_perms = 2000
perm_tstats = np.zeros(n_perms)

for i in range(n_perms):
    perm_post = np.random.permutation(spring_wd_ri["post"].values)
    X_perm = X_obs.copy()
    X_perm["post"] = perm_post
    try:
        m = sm.OLS(spring_wd_ri["total_crashes"].values.astype(float), X_perm).fit()
        perm_tstats[i] = m.tvalues['post']
    except:
        perm_tstats[i] = 0
    if (i+1) % 500 == 0:
        print(f"  Permutation {i+1}/{n_perms}...")

ri_pval = np.mean(np.abs(perm_tstats) >= np.abs(obs_tstat))
print(f"  Observed t-stat: {obs_tstat:.3f}")
print(f"  Randomization p-value: {ri_pval:.4f}")
print(f"  95th percentile of |t|: {np.percentile(np.abs(perm_tstats), 95):.3f}")

all_results["randomization_inference"] = {
    "obs_tstat": float(obs_tstat),
    "ri_pval": float(ri_pval),
    "n_perms": n_perms,
}

# ================================================================
# 6. SUBREDDIT-LEVEL PANEL (Reddit)
# ================================================================
print(f"\n{'='*70}")
print("6. SUBREDDIT-LEVEL PANEL (Spring)")
print("="*70)

# Build subreddit-level panel around DST dates
# Reddit data already has dst_date, dst_type, dst_year columns
reddit_sub = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in city_subs])].copy()
reddit_sub["date"] = pd.to_datetime(reddit_sub["date"])
reddit_sub["dst_date"] = pd.to_datetime(reddit_sub["dst_date"])

# Filter to spring-forward events and compute days_from_dst
reddit_sub_spring = reddit_sub[reddit_sub["dst_type"]=="spring_forward"].copy()
reddit_sub_spring["days_from_dst"] = (reddit_sub_spring["date"] - reddit_sub_spring["dst_date"]).dt.days
reddit_sub_spring = reddit_sub_spring[abs(reddit_sub_spring["days_from_dst"]) <= 14]
reddit_sub_spring["post"] = ((reddit_sub_spring["days_from_dst"]>=1)&(reddit_sub_spring["days_from_dst"]<=5)).astype(float)
reddit_sub_spring["dow"] = reddit_sub_spring["date"].dt.dayofweek
reddit_sub_spring["is_weekend"] = (reddit_sub_spring["dow"]>=5).astype(int)

reddit_sub_panel = reddit_sub_spring[reddit_sub_spring["is_weekend"]==0].copy().to_dict('records')

if reddit_sub_panel:
    rsp = pd.DataFrame(reddit_sub_panel)
    rsp = rsp[rsp["is_weekend"]==0]
    rsp["sub_year"] = rsp["subreddit"] + "_" + rsp["dst_year"].astype(str)

    dummies_dow = pd.get_dummies(rsp["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_sy = pd.get_dummies(rsp["sub_year"], prefix="sy", drop_first=True, dtype=float)
    X_sub = pd.concat([rsp[["post"]].reset_index(drop=True),
                       dummies_dow.reset_index(drop=True),
                       dummies_sy.reset_index(drop=True)], axis=1)
    X_sub = sm.add_constant(X_sub)
    y_sub = rsp["commute_posts"].values.astype(float)

    model_sub = sm.OLS(y_sub, X_sub).fit(cov_type='HC1')
    print(f"  Subreddit-level panel: coef={model_sub.params['post']:+.3f}, p={model_sub.pvalues['post']:.4f}")
    print(f"  N={len(rsp)}, subreddits={rsp['subreddit'].nunique()}")
    all_results["subreddit_panel"] = {
        "coef": float(model_sub.params['post']),
        "pval": float(model_sub.pvalues['post']),
        "n": int(len(rsp)),
        "n_subs": int(rsp['subreddit'].nunique()),
    }

    # 3-city matched subreddits only
    matched_subs = ["nyc","chicago","losangeles"]
    rsp_matched = rsp[rsp["subreddit"].str.lower().isin(matched_subs)]
    if len(rsp_matched) > 10:
        rsp_matched = rsp_matched.copy()
        rsp_matched["sub_year"] = rsp_matched["subreddit"] + "_" + rsp_matched["dst_year"].astype(str)
        dummies_dow_m = pd.get_dummies(rsp_matched["dow"], prefix="dow", drop_first=True, dtype=float)
        dummies_sy_m = pd.get_dummies(rsp_matched["sub_year"], prefix="sy", drop_first=True, dtype=float)
        X_m = pd.concat([rsp_matched[["post"]].reset_index(drop=True),
                         dummies_dow_m.reset_index(drop=True),
                         dummies_sy_m.reset_index(drop=True)], axis=1)
        X_m = sm.add_constant(X_m)
        y_m = rsp_matched["commute_posts"].values.astype(float)
        model_m = sm.OLS(y_m, X_m).fit(cov_type='HC1')
        print(f"  3-city matched:        coef={model_m.params['post']:+.3f}, p={model_m.pvalues['post']:.4f}, N={len(rsp_matched)}")
        all_results["subreddit_panel_3city"] = {
            "coef": float(model_m.params['post']),
            "pval": float(model_m.pvalues['post']),
            "n": int(len(rsp_matched)),
        }
else:
    print("  Could not build subreddit-level panel from available data")

# ================================================================
# SAVE ALL
# ================================================================
print(f"\n{'='*70}")
print("SAVING SUPPLEMENTARY RESULTS")
print("="*70)

with open(RESULTS_DIR / "supplementary_results.json", "w") as f:
    json.dump(all_results, f, indent=2, default=str)

print("Done! Results saved to results/supplementary_results.json")
