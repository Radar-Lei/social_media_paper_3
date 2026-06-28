"""
Round 2 supplementary: Reddit negative control (non-commute posts)
and specification comparison table.
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
import json
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"

# Load data
crash_panel = pd.read_csv(BASE_DIR / "data/analysis/crash_dst_panel.csv")
crash_panel["date"] = pd.to_datetime(crash_panel["date"])
crash_panel["city_year"] = crash_panel["city"] + "_" + crash_panel["dst_year"].astype(str)

reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])
reddit["dst_date"] = pd.to_datetime(reddit["dst_date"])

city_subs = ["nyc","chicago","losangeles","seattle","boston","portland",
             "sanfrancisco","washingtondc","philadelphia","atlanta",
             "denver","minneapolis","transit","bikecommuting"]

all_results = {}

# ================================================================
# 1. NEGATIVE CONTROL: Non-commute posts
# ================================================================
print("="*70)
print("1. NEGATIVE CONTROL: Non-commute posts (platform activity)")
print("="*70)

# Aggregate Reddit data
reddit_filtered = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in city_subs])].copy()

for dst_type_label, dst_type_val in [("spring_forward", "spring_forward"), ("fall_back", "fall_back")]:
    reddit_dst = reddit_filtered[reddit_filtered["dst_type"]==dst_type_val].copy()
    reddit_dst["days_from_dst"] = (reddit_dst["date"] - reddit_dst["dst_date"]).dt.days
    reddit_dst = reddit_dst[abs(reddit_dst["days_from_dst"]) <= 14]
    reddit_dst["dow"] = reddit_dst["date"].dt.dayofweek
    reddit_dst = reddit_dst[reddit_dst["dow"] < 5]  # weekdays

    # Aggregate to daily
    daily = reddit_dst.groupby(["date","days_from_dst","dow","dst_year"]).agg(
        commute=("commute_posts","sum"),
        total=("total_posts","sum"),
        safety=("safety_posts","sum"),
    ).reset_index()
    daily["non_commute"] = daily["total"] - daily["commute"]
    daily["post"] = ((daily["days_from_dst"]>=1)&(daily["days_from_dst"]<=5)).astype(float)

    for label, y_col in [("Commute posts", "commute"), ("Non-commute posts", "non_commute"),
                          ("Total posts", "total"), ("Safety posts", "safety")]:
        dummies_dow = pd.get_dummies(daily["dow"], prefix="dow", drop_first=True, dtype=float)
        dummies_yr = pd.get_dummies(daily["dst_year"], prefix="yr", drop_first=True, dtype=float)
        X = pd.concat([daily[["post"]].reset_index(drop=True),
                       dummies_dow.reset_index(drop=True),
                       dummies_yr.reset_index(drop=True)], axis=1)
        X = sm.add_constant(X)
        y = daily[y_col].values.astype(float)
        model = sm.OLS(y, X).fit(cov_type='HC1')
        coef = float(model.params['post'])
        pval = float(model.pvalues['post'])
        mean_val = daily[y_col].mean()
        sig = "***" if pval<0.01 else "**" if pval<0.05 else "*" if pval<0.10 else ""
        print(f"  {dst_type_label:16s} {label:22s}: coef={coef:+8.2f} ({coef/mean_val*100 if mean_val else 0:+.1f}%) p={pval:.4f} {sig}")
        all_results[f"negctrl_{dst_type_label}_{y_col}"] = {
            "coef": coef, "pval": pval, "pct": coef/mean_val*100 if mean_val else 0, "mean": mean_val
        }

# ================================================================
# 2. SPECIFICATION COMPARISON TABLE for Reddit
# ================================================================
print(f"\n{'='*70}")
print("2. REDDIT SPECIFICATION COMPARISON TABLE (Spring)")
print("="*70)

# Spec A: Aggregated OLS (original, primary)
reddit_spring = reddit_filtered[reddit_filtered["dst_type"]=="spring_forward"].copy()
reddit_spring["days_from_dst"] = (reddit_spring["date"] - reddit_spring["dst_date"]).dt.days
reddit_spring = reddit_spring[abs(reddit_spring["days_from_dst"]) <= 14]
reddit_spring["dow"] = reddit_spring["date"].dt.dayofweek
reddit_spring = reddit_spring[reddit_spring["dow"] < 5]

daily_spring = reddit_spring.groupby(["date","days_from_dst","dow","dst_year"]).agg(
    commute=("commute_posts","sum"),
    total=("total_posts","sum"),
).reset_index()
daily_spring["post"] = ((daily_spring["days_from_dst"]>=1)&(daily_spring["days_from_dst"]<=5)).astype(float)

specs = {}

# Spec A: Aggregated OLS, year + DOW FE
dummies_dow = pd.get_dummies(daily_spring["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_yr = pd.get_dummies(daily_spring["dst_year"], prefix="yr", drop_first=True, dtype=float)
X_a = pd.concat([daily_spring[["post"]].reset_index(drop=True),
                 dummies_dow.reset_index(drop=True),
                 dummies_yr.reset_index(drop=True)], axis=1)
X_a = sm.add_constant(X_a)
model_a = sm.OLS(daily_spring["commute"].values.astype(float), X_a).fit(cov_type='HC1')
specs["A_agg_ols"] = {"coef": float(model_a.params['post']), "pval": float(model_a.pvalues['post']),
                      "n": len(daily_spring), "desc": "Aggregated OLS, year+DOW FE"}

# Spec B: Subreddit-level panel, sub×year + DOW FE
reddit_spring["sub_year"] = reddit_spring["subreddit"] + "_" + reddit_spring["dst_year"].astype(str)
reddit_spring["post"] = ((reddit_spring["days_from_dst"]>=1)&(reddit_spring["days_from_dst"]<=5)).astype(float)
dummies_dow_b = pd.get_dummies(reddit_spring["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_sy = pd.get_dummies(reddit_spring["sub_year"], prefix="sy", drop_first=True, dtype=float)
X_b = pd.concat([reddit_spring[["post"]].reset_index(drop=True),
                 dummies_dow_b.reset_index(drop=True),
                 dummies_sy.reset_index(drop=True)], axis=1)
X_b = sm.add_constant(X_b)
model_b = sm.OLS(reddit_spring["commute_posts"].values.astype(float), X_b).fit(cov_type='HC1')
specs["B_sub_panel"] = {"coef": float(model_b.params['post']), "pval": float(model_b.pvalues['post']),
                        "n": len(reddit_spring), "desc": "Subreddit panel, sub×year+DOW FE"}

# Spec C: 3-city matched only
matched = reddit_spring[reddit_spring["subreddit"].str.lower().isin(["nyc","chicago","losangeles"])].copy()
matched["sub_year"] = matched["subreddit"] + "_" + matched["dst_year"].astype(str)
dummies_dow_c = pd.get_dummies(matched["dow"], prefix="dow", drop_first=True, dtype=float)
dummies_sy_c = pd.get_dummies(matched["sub_year"], prefix="sy", drop_first=True, dtype=float)
X_c = pd.concat([matched[["post"]].reset_index(drop=True),
                 dummies_dow_c.reset_index(drop=True),
                 dummies_sy_c.reset_index(drop=True)], axis=1)
X_c = sm.add_constant(X_c)
model_c = sm.OLS(matched["commute_posts"].values.astype(float), X_c).fit(cov_type='HC1')
specs["C_3city"] = {"coef": float(model_c.params['post']), "pval": float(model_c.pvalues['post']),
                    "n": len(matched), "desc": "3-city matched panel"}

for k, v in specs.items():
    sig = "***" if v["pval"]<0.01 else "**" if v["pval"]<0.05 else "*" if v["pval"]<0.10 else ""
    print(f"  {k:20s}: coef={v['coef']:+.3f}, p={v['pval']:.4f} {sig}, N={v['n']}, {v['desc']}")

all_results["reddit_spec_table"] = specs

# ================================================================
# SAVE
# ================================================================
with open(RESULTS_DIR / "round2_supplementary.json", "w") as f:
    json.dump(all_results, f, indent=2, default=str)

print(f"\n{'='*70}")
print("Done! Results saved.")
print("="*70)
