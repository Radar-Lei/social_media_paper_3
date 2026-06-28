"""
Round 4 Restructure: Reddit analysis responding to reviewer MAJOR issues.

Reviewer MAJOR Issue 1: Geographic mismatch
  - Original: 14 subreddits, only 3 (nyc, chicago, losangeles) match crash cities
  - Fix: Primary analysis uses only 3-city matched subreddits
  - Compare with original 14-sub results as robustness

Reviewer MAJOR Issue 2: Keyword validation
  - Original: No precision/recall evaluation for commute keywords
  - Finding: Raw post text not available (Arctic Shift aggregate API only returns counts)
  - Assessment: Cannot validate; document limitation and recommend alternatives

Analysis plan:
  1. Per-subreddit daily commute post statistics
  2. 3-city matched primary results (spring, fall, asymmetry)
  3. Compare with original 14-sub pooled results
  4. Keyword quality assessment (data availability permitting)
  5. Evaluate whether Reddit section should be retained

Output: results/round4_reddit_restructured.json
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
RESULTS_DIR.mkdir(exist_ok=True)

# ========== LOAD DATA ==========
print("=" * 70)
print("LOADING DATA")
print("=" * 70)

reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])
reddit["dst_date"] = pd.to_datetime(reddit["dst_date"])
reddit["dow"] = reddit["date"].dt.dayofweek
reddit["days_from_dst"] = (reddit["date"] - reddit["dst_date"]).dt.days

print(f"Reddit data: {len(reddit)} records, {reddit['subreddit'].nunique()} subreddits")
print(f"Date range: {reddit['date'].min().date()} to {reddit['date'].max().date()}")

MATCHED_SUBS = ["nyc", "chicago", "losangeles"]
ALL_CITY_SUBS = ["nyc", "chicago", "losangeles", "seattle", "boston", "portland",
                 "sanfrancisco", "washingtondc", "philadelphia", "atlanta",
                 "denver", "minneapolis"]
TRANSPORT_SUBS = ["transit", "bikecommuting"]

# ====================================================================
# SECTION 1: PER-SUBREDDIT DAILY COMMUTE POST STATISTICS
# ====================================================================
print(f"\n{'='*70}")
print("1. PER-SUBREDDIT DAILY COMMUTE POST STATISTICS")
print("=" * 70)

sub_stats = reddit.groupby("subreddit").agg(
    total_days=("date", "count"),
    avg_commute=("commute_posts", "mean"),
    avg_total=("total_posts", "mean"),
    sum_commute=("commute_posts", "sum"),
    sum_total=("total_posts", "sum"),
    commute_pct=("commute_posts", lambda x: x.sum() / max(x.sum(), 1) * 100),
).sort_values("sum_commute", ascending=False)

# Recalculate commute_pct properly
sub_stats["commute_pct"] = sub_stats["sum_commute"] / sub_stats["sum_total"] * 100

print(f"\n{'Subreddit':<18s} {'Days':>6s} {'Avg commute/day':>16s} {'Total commute':>14s} {'% commute':>10s} {'Match crash city?':>16s}")
print("-" * 85)

for sub, row in sub_stats.iterrows():
    is_match = "YES" if sub.lower() in MATCHED_SUBS else "no"
    print(f"  {sub:<16s} {int(row['total_days']):6d} {row['avg_commute']:16.2f} "
          f"{int(row['sum_commute']):14d} {row['commute_pct']:9.1f}% {is_match:>16s}")

# Geographic mismatch summary
matched_total = sub_stats.loc[sub_stats.index.str.lower().isin(MATCHED_SUBS), "sum_commute"].sum()
all_total = sub_stats["sum_commute"].sum()
print(f"\n  3-city matched commute posts: {matched_total:,} ({matched_total/all_total*100:.1f}%)")
print(f"  Other sub commute posts:      {all_total - matched_total:,} ({(all_total-matched_total)/all_total*100:.1f}%)")

# ====================================================================
# SECTION 2: 3-CITY MATCHED ANALYSIS
# ====================================================================
print(f"\n{'='*70}")
print("2. 3-CITY MATCHED PRIMARY RESULTS")
print("=" * 70)

# Helper: Wild cluster bootstrap (Webb 2023 six-point distribution)
def wild_cluster_bootstrap(y, X, clusters, var_name, n_boot=999, seed=2026):
    rng = np.random.default_rng(seed)
    cluster_ids = np.asarray(clusters)
    unique_clusters = np.unique(cluster_ids)
    n_clusters = len(unique_clusters)

    model_orig = sm.OLS(y, X).fit()
    observed_coef = model_orig.params[var_name]
    boot_coefs = np.zeros(n_boot)
    residuals = model_orig.resid

    webb_weights = np.array([
        -np.sqrt(3)/2, -np.sqrt(3)/2, -1/np.sqrt(2),
         1/np.sqrt(2),  np.sqrt(3)/2,  np.sqrt(3)/2
    ])

    for b in range(n_boot):
        w = rng.choice(webb_weights, size=n_clusters)
        weight_map = dict(zip(unique_clusters, w))
        boot_weights = np.array([weight_map[c] for c in cluster_ids])
        W = np.sqrt(np.abs(boot_weights))
        X_weighted = X * W[:, None]
        y_weighted = y * W
        try:
            model_b = sm.OLS(y_weighted, X_weighted).fit()
            boot_coefs[b] = model_b.params[var_name]
        except Exception:
            boot_coefs[b] = 0.0

    p_val = np.mean(np.abs(boot_coefs) >= np.abs(observed_coef))
    p_val_symmetric = np.mean(boot_coefs >= observed_coef)
    p_val_two_sided = 2 * min(p_val_symmetric, 1 - p_val_symmetric)
    p_val_two_sided = min(p_val_two_sided, 1.0)

    return {
        "observed_coef": float(observed_coef),
        "n_boot": n_boot,
        "n_clusters": int(n_clusters),
        "webb_pval_abs": float(p_val),
        "webb_pval_symmetric": float(p_val_two_sided),
    }


def build_daily_design(daily, treatment_vars):
    """Build X matrix with DOW and year FE (for aggregated daily data)."""
    dummies_dow = pd.get_dummies(daily["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_yr = pd.get_dummies(daily["dst_year"], prefix="yr", drop_first=True, dtype=float)
    X = pd.concat([daily[treatment_vars].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_yr.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    return X


def build_panel_design(panel, treatment_vars, fe_col):
    """Build X matrix with DOW and sub*year FE (for subreddit-level panel)."""
    dummies_dow = pd.get_dummies(panel["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe = pd.get_dummies(panel[fe_col], prefix="fe", drop_first=True, dtype=float)
    X = pd.concat([panel[treatment_vars].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_fe.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    return X


def run_spec(data, y_col, treatment_vars, fe_col=None, cluster_col="dst_year", bootstrap=True):
    """Run OLS with year-clustered SE and optional wild bootstrap."""
    if fe_col:
        X = build_panel_design(data, treatment_vars, fe_col)
    else:
        X = build_daily_design(data, treatment_vars)

    y = data[y_col].values.astype(float)
    clusters = data[cluster_col].values

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': clusters})

    result = {
        "coef": float(model.params[treatment_vars[0]]),
        "se": float(model.bse[treatment_vars[0]]),
        "pval": float(model.pvalues[treatment_vars[0]]),
        "n": int(len(data)),
        "n_clusters": int(len(np.unique(clusters))),
    }

    ci = model.conf_int().loc[treatment_vars[0]]
    result["ci_l"] = float(ci[0])
    result["ci_u"] = float(ci[1])

    if bootstrap:
        wcb = wild_cluster_bootstrap(y, X, clusters, treatment_vars[0], n_boot=999)
        result["wild_bootstrap"] = wcb

    return result


def print_result(label, r, mean_y=None):
    """Pretty-print a result."""
    sig = "***" if r["pval"] < 0.01 else "**" if r["pval"] < 0.05 else "*" if r["pval"] < 0.10 else ""
    pct = f"({r['coef']/mean_y*100:+.1f}%)" if mean_y and mean_y > 0 else ""
    wcb_p = ""
    if "wild_bootstrap" in r:
        wcb_p = f" Webb_p={r['wild_bootstrap']['webb_pval_abs']:.3f}"
    print(f"  {label:30s}: {r['coef']:+8.3f} [{r['ci_l']:+.2f},{r['ci_u']:+.2f}] "
          f"SE={r['se']:.3f} p={r['pval']:.4f}{sig} n={r['n']} k={r['n_clusters']}{pct}{wcb_p}")


# --- Filter to 3-city matched subreddits, weekdays, bw=14 ---
reddit_3c = reddit[reddit["subreddit"].str.lower().isin(MATCHED_SUBS)].copy()
reddit_3c_wd = reddit_3c[(reddit_3c["dow"] < 5) & (abs(reddit_3c["days_from_dst"]) <= 14)].copy()
reddit_3c_wd["post"] = ((reddit_3c_wd["days_from_dst"] >= 1) & (reddit_3c_wd["days_from_dst"] <= 5)).astype(float)
reddit_3c_wd["sub_year"] = reddit_3c_wd["subreddit"] + "_" + reddit_3c_wd["dst_year"].astype(str)

# Pooled daily (aggregate 3 subs per day)
daily_3c = reddit_3c_wd.groupby(["date", "days_from_dst", "dow", "dst_year", "dst_type"]).agg(
    commute=("commute_posts", "sum"),
    total=("total_posts", "sum"),
    safety=("safety_posts", "sum"),
).reset_index()
daily_3c["post"] = ((daily_3c["days_from_dst"] >= 1) & (daily_3c["days_from_dst"] <= 5)).astype(float)

results = {}

# --- 2a. Spring, 3-city aggregated ---
print("\n--- 2a. SPRING: 3-city aggregated daily ---")
spring_daily_3c = daily_3c[daily_3c["dst_type"] == "spring_forward"].copy()
r = run_spec(spring_daily_3c, "commute", ["post"])
mean_commute = spring_daily_3c["commute"].mean()
print_result("Spring 3-city agg (year FE)", r, mean_commute)
results["spring_3city_agg"] = {**r, "mean": float(mean_commute)}

# --- 2b. Spring, 3-city subreddit panel ---
print("\n--- 2b. SPRING: 3-city subreddit panel (sub*year FE) ---")
spring_panel_3c = reddit_3c_wd[reddit_3c_wd["dst_type"] == "spring_forward"].copy()
r_panel = run_spec(spring_panel_3c, "commute_posts", ["post"], fe_col="sub_year")
mean_panel = spring_panel_3c["commute_posts"].mean()
print_result("Spring 3-city panel (sub*yr FE)", r_panel, mean_panel)
results["spring_3city_panel"] = {**r_panel, "mean": float(mean_panel)}

# --- 2c. Fall, 3-city aggregated ---
print("\n--- 2c. FALL: 3-city aggregated daily ---")
fall_daily_3c = daily_3c[daily_3c["dst_type"] == "fall_back"].copy()
r_fall = run_spec(fall_daily_3c, "commute", ["post"])
mean_fall = fall_daily_3c["commute"].mean()
print_result("Fall 3-city agg (year FE)", r_fall, mean_fall)
results["fall_3city_agg"] = {**r_fall, "mean": float(mean_fall)}

# --- 2d. Fall, 3-city subreddit panel ---
print("\n--- 2d. FALL: 3-city subreddit panel (sub*year FE) ---")
fall_panel_3c = reddit_3c_wd[reddit_3c_wd["dst_type"] == "fall_back"].copy()
r_fall_panel = run_spec(fall_panel_3c, "commute_posts", ["post"], fe_col="sub_year")
mean_fall_panel = fall_panel_3c["commute_posts"].mean()
print_result("Fall 3-city panel (sub*yr FE)", r_fall_panel, mean_fall_panel)
results["fall_3city_panel"] = {**r_fall_panel, "mean": float(mean_fall_panel)}

# --- 2e. Asymmetry test (spring x post interaction) ---
print("\n--- 2e. ASYMMETRY TEST: spring x post interaction ---")
pooled_daily_3c = daily_3c.copy()
pooled_daily_3c["spring"] = (pooled_daily_3c["dst_type"] == "spring_forward").astype(float)
pooled_daily_3c["spring_post"] = pooled_daily_3c["spring"] * pooled_daily_3c["post"]

r_asym = run_spec(pooled_daily_3c, "commute", ["post", "spring", "spring_post"])
print(f"  post (fall baseline): {r_asym['coef']:+.3f} p={r_asym['pval']:.4f}")
# Need to get individual coefs
X_asym = build_daily_design(pooled_daily_3c, ["post", "spring", "spring_post"])
y_asym = pooled_daily_3c["commute"].values.astype(float)
clusters_asym = pooled_daily_3c["dst_year"].values
model_asym = sm.OLS(y_asym, X_asym).fit(cov_type='cluster', cov_kwds={'groups': clusters_asym})
for var in ["post", "spring", "spring_post"]:
    sig = "***" if model_asym.pvalues[var] < 0.01 else "**" if model_asym.pvalues[var] < 0.05 else "*" if model_asym.pvalues[var] < 0.10 else ""
    print(f"  {var:15s}: {model_asym.params[var]:+8.3f} SE={model_asym.bse[var]:.3f} p={model_asym.pvalues[var]:.4f} {sig}")

wcb_asym = wild_cluster_bootstrap(y_asym, X_asym, clusters_asym, "spring_post", n_boot=999)
print(f"  Wild bootstrap (interaction): Webb_p={wcb_asym['webb_pval_abs']:.3f}")

results["asymmetry_3city"] = {
    "post": {"coef": float(model_asym.params["post"]), "se": float(model_asym.bse["post"]),
             "pval": float(model_asym.pvalues["post"])},
    "spring": {"coef": float(model_asym.params["spring"]), "se": float(model_asym.bse["spring"]),
               "pval": float(model_asym.pvalues["spring"])},
    "spring_post": {"coef": float(model_asym.params["spring_post"]),
                    "se": float(model_asym.bse["spring_post"]),
                    "pval": float(model_asym.pvalues["spring_post"]),
                    "wild_bootstrap": wcb_asym},
    "n": int(len(pooled_daily_3c)),
    "n_clusters": int(len(np.unique(clusters_asym))),
}

# ====================================================================
# SECTION 3: COMPARISON WITH ORIGINAL 14-SUB RESULTS
# ====================================================================
print(f"\n{'='*70}")
print("3. COMPARISON: 3-CITY MATCHED vs ORIGINAL 14-SUB")
print("=" * 70)

# 14-sub aggregated daily
reddit_all = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in ALL_CITY_SUBS + TRANSPORT_SUBS])].copy()
reddit_all_wd = reddit_all[(reddit_all["dow"] < 5) & (abs(reddit_all["days_from_dst"]) <= 14)].copy()
daily_14sub = reddit_all_wd.groupby(["date", "days_from_dst", "dow", "dst_year", "dst_type"]).agg(
    commute=("commute_posts", "sum"),
    total=("total_posts", "sum"),
).reset_index()
daily_14sub["post"] = ((daily_14sub["days_from_dst"] >= 1) & (daily_14sub["days_from_dst"] <= 5)).astype(float)

# Spring 14-sub
spring_daily_14 = daily_14sub[daily_14sub["dst_type"] == "spring_forward"].copy()
r_14_spring = run_spec(spring_daily_14, "commute", ["post"])
mean_14 = spring_daily_14["commute"].mean()
print_result("Spring 14-sub agg (year FE)", r_14_spring, mean_14)
results["spring_14sub_agg"] = {**r_14_spring, "mean": float(mean_14)}

# Fall 14-sub
fall_daily_14 = daily_14sub[daily_14sub["dst_type"] == "fall_back"].copy()
r_14_fall = run_spec(fall_daily_14, "commute", ["post"])
mean_14_fall = fall_daily_14["commute"].mean()
print_result("Fall 14-sub agg (year FE)", r_14_fall, mean_14_fall)
results["fall_14sub_agg"] = {**r_14_fall, "mean": float(mean_14_fall)}

# Comparison table
print(f"\n{'='*70}")
print("COMPARISON TABLE")
print("=" * 70)
print(f"{'Specification':<35s} {'Coef':>8s} {'SE':>7s} {'p':>8s} {'Webb p':>8s} {'N':>6s}")
print("-" * 75)

comparison_data = [
    ("Spring 14-sub agg", results["spring_14sub_agg"]),
    ("Spring 3-city agg", results["spring_3city_agg"]),
    ("Spring 3-city panel", results["spring_3city_panel"]),
    ("Fall 14-sub agg", results["fall_14sub_agg"]),
    ("Fall 3-city agg", results["fall_3city_agg"]),
    ("Fall 3-city panel", results["fall_3city_panel"]),
]

for label, r in comparison_data:
    wcb_p = r.get("wild_bootstrap", {}).get("webb_pval_abs", None)
    wcb_str = f"{wcb_p:.3f}" if wcb_p else "N/A"
    print(f"  {label:<33s} {r['coef']:+8.3f} {r['se']:7.3f} {r['pval']:8.4f} {wcb_str:>8s} {r['n']:6d}")

# ====================================================================
# SECTION 4: NEGATIVE CONTROL TESTS (3-city matched)
# ====================================================================
print(f"\n{'='*70}")
print("4. NEGATIVE CONTROL TESTS (3-city matched)")
print("=" * 70)

for dst_label, dst_data in [("spring", spring_daily_3c), ("fall", fall_daily_3c)]:
    dst_nc = dst_data.copy()
    dst_nc["non_commute"] = dst_nc["total"] - dst_nc["commute"]

    for label, col in [("Commute posts", "commute"), ("Non-commute posts", "non_commute"),
                        ("Total posts", "total"), ("Safety posts", "safety")]:
        r_nc = run_spec(dst_nc, col, ["post"])
        mean_nc = dst_nc[col].mean()
        pct = r_nc["coef"] / mean_nc * 100 if mean_nc > 0 else 0
        sig = "***" if r_nc["pval"] < 0.01 else "**" if r_nc["pval"] < 0.05 else "*" if r_nc["pval"] < 0.10 else ""
        print(f"  {dst_label:8s} {label:22s}: {r_nc['coef']:+8.3f} ({pct:+.1f}%) p={r_nc['pval']:.4f} {sig}")
        results[f"negctrl_3c_{dst_label}_{col}"] = {**r_nc, "pct": pct, "mean": float(mean_nc)}

# ====================================================================
# SECTION 5: KEYWORD QUALITY ASSESSMENT
# ====================================================================
print(f"\n{'='*70}")
print("5. KEYWORD QUALITY ASSESSMENT")
print("=" * 70)

# Keywords used (from 01b_reddit_daily_counts.py)
COMMUTE_KEYWORDS = [
    "commute", "traffic", "delay", "subway", "bus", "train", "crash",
    "accident", "congestion", "metro", "highway", "freeway", "gridlock",
    "CTA", "MBTA", "BART", "MTA", "SEPTA", "MARTA", "transit", "pedestrian", "cyclist"
]
SAFETY_KEYWORDS = [
    "unsafe", "crime", "mugged", "scary", "stabbed", "attacked",
    "assault", "robbery", "shooting", "homeless", "harass"
]

print(f"\n  Commute keywords ({len(COMMUTE_KEYWORDS)}): {', '.join(COMMUTE_KEYWORDS)}")
print(f"\n  Safety keywords ({len(SAFETY_KEYWORDS)}): {', '.join(SAFETY_KEYWORDS)}")

# Check for raw post text data
print(f"\n  Checking for raw post text data...")
raw_text_dirs = [
    BASE_DIR / "data/reddit_pushshift/raw",
    BASE_DIR / "data/reddit_pushshift/posts",
    BASE_DIR / "data/reddit_posts",
]
has_raw_text = False
for d in raw_text_dirs:
    if d.exists():
        print(f"    Found: {d}")
        has_raw_text = True
    else:
        print(f"    Not found: {d}")

if not has_raw_text:
    print(f"\n  RESULT: No raw post text data available.")
    print(f"  DATA SOURCE: Arctic Shift aggregate API returns only daily counts, not post text.")
    print(f"  IMPLICATION: Cannot perform precision/recall validation of keyword matching.")

keyword_assessment = {
    "can_validate": False,
    "reason": "Arctic Shift aggregate API returns only daily counts, no post text available",
    "commute_keywords": COMMUTE_KEYWORDS,
    "safety_keywords": SAFETY_KEYWORDS,
    "keyword_concerns": [
        "Broad terms like 'crash', 'accident', 'delay' may match non-commute posts",
        "City-specific acronyms (CTA, MTA, etc.) may miss generic transit discussion",
        "'transit' overlaps between commute and non-commute transit topics",
        "No negative keywords to exclude non-commute uses of terms like 'crash'",
    ],
    "recommended_alternatives": [
        "LLM-assisted classification: Use GPT-4 or Claude to classify a random sample of posts",
        "Manual annotation: Draw 200-500 random posts, annotate commute vs non-commute",
        "Precision-focused approach: Use stricter keyword combinations (e.g., 'commute AND [subway|traffic|delay]')",
        "Alternative data source: Use full Reddit API or Pushshift archive to download post text",
    ],
    "estimated_noise_impact": (
        "With broad OR-joined keywords, false positives likely inflate commute counts by "
        "an unknown factor. This biases coefficients toward zero if noise is random, "
        "but could create spurious signals if noise correlates with DST timing."
    ),
}

results["keyword_assessment"] = keyword_assessment

# ====================================================================
# SECTION 6: DROP-MISSING ANALYSIS (matching crash panel approach)
# ====================================================================
print(f"\n{'='*70}")
print("6. DROP-MISSING ANALYSIS (matching crash panel's missing-value handling)")
print("=" * 70)

# Check: Are there any dates with zero commute+total posts that indicate missing data?
# For Reddit data from Arctic Shift API, 0 likely means no data, not zero posts.
# But the API counts posts matching query, so 0 = genuinely zero matching posts.

# Check for suspicious zero-total-post days (possible data gaps)
daily_3c_check = reddit_3c.groupby("date").agg(
    total=("total_posts", "sum"),
    commute=("commute_posts", "sum"),
).reset_index()

zero_total = daily_3c_check[daily_3c_check["total"] == 0]
print(f"\n  Days with zero total posts in 3-city subs: {len(zero_total)}")
if len(zero_total) > 0:
    print(f"    These likely indicate API data gaps, not genuine zero-activity days.")
    print(f"    Dates: {zero_total['date'].dt.strftime('%Y-%m-%d').tolist()[:20]}...")
else:
    print(f"    No zero-total days found. Data appears complete.")

# For Reddit: since the API returns counts (not downloading individual posts),
# zero counts from the API are meaningful (no posts matched), not missing data.
# However, if total_posts = 0 AND commute_posts = 0, that's ambiguous.
# The crash analysis had a different issue: missing city-day observations entirely.

# Check sub-specific coverage
print(f"\n  Subreddit-level coverage:")
for sub in MATCHED_SUBS:
    sub_data = reddit[reddit["subreddit"].str.lower() == sub]
    zero_days = (sub_data["total_posts"] == 0).sum()
    total_days = len(sub_data)
    print(f"    {sub}: {total_days} days, {zero_days} zero-total days ({zero_days/total_days*100:.1f}%)")

drop_missing_assessment = {
    "note": "Reddit data uses Arctic Shift aggregate API counts, not downloaded post records.",
    "issue_difference_from_crashes": (
        "Crash data had missing city-day observations (no record for that city on that date), "
        "which were incorrectly zero-filled. Reddit data has daily counts from the API where "
        "zero means no posts matched the query that day. The data structure is different."
    ),
    "zero_total_days": int(len(zero_total)),
    "data_quality": "complete" if len(zero_total) == 0 else "has_gaps",
}
results["drop_missing_assessment"] = drop_missing_assessment

# If there are zero-total days, re-run with those dropped
if len(zero_total) > 0:
    zero_dates = set(zero_total["date"])
    print(f"\n  Re-running with {len(zero_dates)} zero-total dates dropped:")
    spring_dm = spring_daily_3c[~spring_daily_3c["date"].isin(zero_dates)].copy()
    if len(spring_dm) > 0:
        r_dm = run_spec(spring_dm, "commute", ["post"])
        print_result("Spring 3-city (drop zero-total)", r_dm, spring_dm["commute"].mean())
        results["spring_3city_drop_missing"] = {**r_dm, "mean": float(spring_dm["commute"].mean()),
                                                  "n_dropped": len(zero_dates)}

# ====================================================================
# SECTION 7: STATISTICAL POWER ASSESSMENT
# ====================================================================
print(f"\n{'='*70}")
print("7. STATISTICAL POWER ASSESSMENT")
print("=" * 70)

# Calculate minimum detectable effect (MDE) for 3-city analysis
# Using formula: MDE = t_{alpha/2, df} * SE * sqrt(N/n_clusters) approximately
from scipy import stats as sp_stats

for label, r_key in [("Spring 3-city agg", "spring_3city_agg"),
                      ("Spring 3-city panel", "spring_3city_panel"),
                      ("Fall 3-city agg", "fall_3city_agg")]:
    r = results[r_key]
    se = r["se"]
    n = r["n"]
    k = r["n_clusters"]
    mean_y = r["mean"]

    # MDE at 80% power, alpha=0.05 (two-sided)
    # For clustered SE, use t_crit * SE as approximate MDE
    t_crit = sp_stats.t.ppf(0.975, df=n - 20)  # approximate df
    mde = t_crit * se * 2.8  # factor for 80% power with cluster adjustment
    mde_pct = mde / mean_y * 100 if mean_y > 0 else 0

    print(f"  {label:30s}: SE={se:.3f}, N={n}, k={k}, mean={mean_y:.1f}")
    print(f"    Approx MDE (80% power): {mde:+.2f} posts ({mde_pct:+.1f}%)")
    print(f"    Current coef: {r['coef']:+.3f} ({r['coef']/mean_y*100:+.1f}%)")

power_assessment = {}
for r_key in ["spring_3city_agg", "spring_3city_panel", "fall_3city_agg"]:
    r = results[r_key]
    se = r["se"]
    mean_y = r["mean"]
    t_crit = sp_stats.t.ppf(0.975, df=r["n"] - 20)
    mde = t_crit * se * 2.8
    power_assessment[r_key] = {
        "mde": float(mde),
        "mde_pct": float(mde / mean_y * 100) if mean_y > 0 else 0,
        "se": float(se),
        "n": r["n"],
        "n_clusters": r["n_clusters"],
        "mean_y": float(mean_y),
    }
results["power_assessment"] = power_assessment

# ====================================================================
# SECTION 8: EVALUATION - SHOULD REDDIT BE RETAINED?
# ====================================================================
print(f"\n{'='*70}")
print("8. EVALUATION: SHOULD REDDIT SECTION BE RETAINED?")
print("=" * 70)

# Gather evidence
spring_3c_p = results["spring_3city_agg"]["pval"]
fall_3c_p = results["fall_3city_agg"]["pval"]
asym_p = results["asymmetry_3city"]["spring_post"]["pval"]
wcb_spring = results["spring_3city_agg"].get("wild_bootstrap", {}).get("webb_pval_abs", None)
wcb_fall = results["fall_3city_agg"].get("wild_bootstrap", {}).get("webb_pval_abs", None)
wcb_asym = results["asymmetry_3city"]["spring_post"].get("wild_bootstrap", {}).get("webb_pval_abs", None)

print("\n  Evidence summary:")
print(f"    Spring 3-city:         p={spring_3c_p:.4f}, Webb_p={wcb_spring:.3f}" if wcb_spring else f"    Spring 3-city:         p={spring_3c_p:.4f}, Webb_p=N/A")
print(f"    Fall 3-city:           p={fall_3c_p:.4f}, Webb_p={wcb_fall:.3f}" if wcb_fall else f"    Fall 3-city:           p={fall_3c_p:.4f}, Webb_p=N/A")
print(f"    Asymmetry interaction: p={asym_p:.4f}, Webb_p={wcb_asym:.3f}" if wcb_asym else f"    Asymmetry interaction: p={asym_p:.4f}, Webb_p=N/A")

# Check if any signal survives
has_spring_signal = spring_3c_p < 0.10 or (wcb_spring and wcb_spring < 0.10)
has_fall_signal = fall_3c_p < 0.10 or (wcb_fall and wcb_fall < 0.10)
has_asym_signal = asym_p < 0.10 or (wcb_asym and wcb_asym < 0.10)

print(f"\n  Signal detection (p < 0.10):")
print(f"    Spring effect:      {'YES' if has_spring_signal else 'NO'}")
print(f"    Fall effect:        {'YES' if has_fall_signal else 'NO'}")
print(f"    Asymmetry effect:   {'YES' if has_asym_signal else 'NO'}")

any_signal = has_spring_signal or has_fall_signal or has_asym_signal

# Build recommendation
issues = [
    "Geographic mismatch: Only 3 of 14 subreddits correspond to crash cities",
    "Keyword validation impossible: No raw post text available for precision/recall",
    f"3-city matched results show {'some' if any_signal else 'no'} signal at p<0.10",
    f"Wild cluster bootstrap p-values {'partially support' if any_signal else 'do not support'} findings",
    "Standard errors are large relative to coefficients (low precision)",
    "Crash results are the primary contribution; Reddit is a supplementary channel",
]

if any_signal:
    recommendation = {
        "action": "RETAIN as exploratory/supplementary analysis",
        "rationale": (
            "Some signal persists in 3-city matched analysis. Reddit provides an alternative "
            "data channel (public discourse) that complements crash data. However, limitations "
            "must be clearly stated."
        ),
        "required_caveats": [
            "Acknowledge geographic mismatch and restriction to 3-city subs",
            "State that keyword validation was not possible due to API limitations",
            "Present only 3-city matched results as primary; 14-sub results as appendix",
            "Report both conventional and wild bootstrap p-values",
            "Frame as 'exploratory evidence' rather than 'confirmatory analysis'",
        ],
        "strength_of_evidence": "weak" if not (has_spring_signal and has_asym_signal) else "moderate",
    }
else:
    recommendation = {
        "action": "DOWNGRADE or REMOVE",
        "rationale": (
            "After restricting to 3-city matched subreddits, no statistically meaningful "
            "signal remains. Combined with the inability to validate keywords, the Reddit "
            "analysis does not add credible evidence beyond the crash results."
        ),
        "alternatives": [
            "Option A: Brief exploratory mention (1-2 sentences) with caveat about data limitations",
            "Option B: Move entirely to supplementary materials",
            "Option C: Remove from paper entirely",
            "Option D: Replace with a properly validated study (new data collection required)",
        ],
        "strength_of_evidence": "negligible",
    }

recommendation["issues"] = issues
results["recommendation"] = recommendation

print(f"\n  RECOMMENDATION: {recommendation['action']}")
print(f"  Strength of evidence: {recommendation['strength_of_evidence']}")
print(f"  Rationale: {recommendation['rationale']}")
if "required_caveats" in recommendation:
    print(f"\n  Required caveats:")
    for c in recommendation["required_caveats"]:
        print(f"    - {c}")
if "alternatives" in recommendation:
    print(f"\n  Alternatives:")
    for a in recommendation["alternatives"]:
        print(f"    - {a}")

# ====================================================================
# SECTION 9: SUMMARY STATISTICS TABLE
# ====================================================================
print(f"\n{'='*70}")
print("9. SUMMARY STATISTICS TABLE")
print("=" * 70)

summary_stats = {}

for dst_type in ["spring_forward", "fall_back"]:
    dst_label = "spring" if dst_type == "spring_forward" else "fall"
    dst_data = daily_3c[daily_3c["dst_type"] == dst_type]
    pre = dst_data[dst_data["post"] == 0]
    post = dst_data[dst_data["post"] == 1]

    summary_stats[dst_label] = {
        "n_obs": len(dst_data),
        "n_pre": len(pre),
        "n_post": len(post),
        "pre_mean_commute": float(pre["commute"].mean()),
        "post_mean_commute": float(post["commute"].mean()),
        "pre_sd_commute": float(pre["commute"].std()),
        "post_sd_commute": float(post["commute"].std()),
        "raw_diff": float(post["commute"].mean() - pre["commute"].mean()),
        "pre_mean_total": float(pre["total"].mean()),
        "post_mean_total": float(post["total"].mean()),
    }

    print(f"\n  {dst_label.upper()} (3-city, weekdays, |days|<=14):")
    print(f"    Observations: {len(dst_data)} (pre={len(pre)}, post={len(post)})")
    print(f"    Commute posts: pre={pre['commute'].mean():.2f}, post={post['commute'].mean():.2f}, "
          f"raw diff={post['commute'].mean()-pre['commute'].mean():+.2f}")
    print(f"    Total posts:   pre={pre['total'].mean():.2f}, post={post['total'].mean():.2f}")

results["summary_stats"] = summary_stats

# ====================================================================
# SAVE RESULTS
# ====================================================================
output = {
    "description": "Reddit restructured analysis: 3-city matched results addressing reviewer MAJOR issues",
    "reviewer_issues": {
        "issue_1_geographic_mismatch": (
            "Original analysis used 14 subreddits, only 3 matching crash cities (NYC, Chicago, LA). "
            "This analysis restricts to 3-city matched subreddits as primary specification."
        ),
        "issue_2_keyword_validation": (
            "No precision/recall evaluation of commute keywords. Raw post text unavailable "
            "(Arctic Shift aggregate API returns only counts). Cannot validate."
        ),
    },
    "subreddit_composition": {
        "matched_subs": MATCHED_SUBS,
        "all_city_subs": ALL_CITY_SUBS,
        "transport_subs": TRANSPORT_SUBS,
        "matched_commute_pct": float(matched_total / all_total * 100),
    },
    "results": results,
}

output_path = RESULTS_DIR / "round4_reddit_restructured.json"
with open(output_path, "w") as f:
    json.dump(output, f, indent=2, default=str)

print(f"\n{'='*70}")
print("DONE")
print("=" * 70)
print(f"Results saved to: {output_path}")
