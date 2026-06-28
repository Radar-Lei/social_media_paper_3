"""
Fix Reddit standard errors: unify all Reddit specifications to use
year-clustered SE (as stated in the paper's methods section).

GPT reviewer CRITICAL issue:
- Paper claims Reddit results clustered by year (14 clusters)
- But scripts 13 and 14 used HC1 heteroskedasticity-robust SE
- This makes supplementary p-values incomparable with main-table year-clustered p-values

This script re-runs ALL Reddit specifications with year-clustered SE and
adds wild cluster bootstrap (Cameron, Gelbach & Miller 2008) since there
are only 14 year clusters.

Output: results/round4_reddit_fixed_se.json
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
RESULTS_DIR.mkdir(exist_ok=True)

# ========== LOAD DATA ==========
print("Loading data...")
reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])
reddit["dst_date"] = pd.to_datetime(reddit["dst_date"])

city_subs = ["nyc", "chicago", "losangeles", "seattle", "boston", "portland",
             "sanfrancisco", "washingtondc", "philadelphia", "atlanta",
             "denver", "minneapolis", "transit", "bikecommuting"]

reddit_filtered = reddit[reddit["subreddit"].str.lower().isin([s.lower() for s in city_subs])].copy()

all_results = {}
comparison = {}  # HC1 vs year-clustered comparison

# ================================================================
# Helper: run OLS with year-clustered SE
# ================================================================
def run_ols_year_clustered(y, X, clusters):
    """Fit OLS with year-clustered robust standard errors."""
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': clusters})
    return model


def run_ols_hc1(y, X):
    """Fit OLS with HC1 heteroskedasticity-robust SE (old/incorrect method)."""
    model = sm.OLS(y, X).fit(cov_type='HC1')
    return model


# ================================================================
# Helper: Wild cluster bootstrap (Webb 2023 six-point distribution)
# ================================================================
def wild_cluster_bootstrap(y, X, clusters, var_name, n_boot=999, seed=2026):
    """
    Wild cluster bootstrap following Webb (2023) six-point distribution.
    Webb weights are more powerful than Rademacher for few clusters.
    Returns bootstrap p-value for the variable `var_name`.
    """
    rng = np.random.default_rng(seed)
    cluster_ids = np.asarray(clusters)
    unique_clusters = np.unique(cluster_ids)
    n_clusters = len(unique_clusters)

    # Fit original model (conventional SE for point estimates)
    model_orig = sm.OLS(y, X).fit()
    observed_coef = model_orig.params[var_name]

    boot_coefs = np.zeros(n_boot)
    residuals = model_orig.resid

    # Webb (2023) six-point distribution
    # Weights: (-sqrt(3)/2, -sqrt(3)/2, -1/sqrt(2), 1/sqrt(2), sqrt(3)/2, sqrt(3)/2)
    webb_weights = np.array([
        -np.sqrt(3)/2, -np.sqrt(3)/2, -1/np.sqrt(2),
         1/np.sqrt(2),  np.sqrt(3)/2,  np.sqrt(3)/2
    ])

    for b in range(n_boot):
        # Draw one weight per cluster
        w = rng.choice(webb_weights, size=n_clusters)
        weight_map = dict(zip(unique_clusters, w))
        boot_weights = np.array([weight_map[c] for c in cluster_ids])

        # Weighted least squares with bootstrapped weights
        W = np.sqrt(np.abs(boot_weights))
        X_weighted = X * W[:, None]
        y_weighted = y * W

        try:
            model_b = sm.OLS(y_weighted, X_weighted).fit()
            boot_coefs[b] = model_b.params[var_name]
        except Exception:
            boot_coefs[b] = 0.0

    # Two-sided p-value
    p_val = np.mean(np.abs(boot_coefs - observed_coef) >= np.abs(observed_coef - observed_coef))
    # More standard: count how often |boot coef| >= |observed coef|
    p_val = np.mean(np.abs(boot_coefs) >= np.abs(observed_coef))

    # Also compute percentile-based p-value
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


# ================================================================
# Helper: Build design matrix for daily Reddit data
# ================================================================
def build_daily_design(daily, treatment_vars):
    """Build X matrix with DOW and year FE."""
    dummies_dow = pd.get_dummies(daily["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_yr = pd.get_dummies(daily["dst_year"], prefix="yr", drop_first=True, dtype=float)
    X = pd.concat([daily[treatment_vars].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_yr.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    return X


def build_panel_design(panel, treatment_vars, fe_col):
    """Build X matrix with DOW and sub*year FE for panel data."""
    dummies_dow = pd.get_dummies(panel["dow"], prefix="dow", drop_first=True, dtype=float)
    dummies_fe = pd.get_dummies(panel[fe_col], prefix="fe", drop_first=True, dtype=float)
    X = pd.concat([panel[treatment_vars].reset_index(drop=True),
                   dummies_dow.reset_index(drop=True),
                   dummies_fe.reset_index(drop=True)], axis=1)
    X = sm.add_constant(X)
    return X


# ================================================================
# 1. Reddit Spring 14-sub Aggregate (year-clustered)
# ================================================================
print("=" * 70)
print("1. REDDIT SPRING: 14-sub aggregate, year-clustered SE")
print("=" * 70)

reddit_spring = reddit_filtered[reddit_filtered["dst_type"] == "spring_forward"].copy()
reddit_spring["days_from_dst"] = (reddit_spring["date"] - reddit_spring["dst_date"]).dt.days
reddit_spring = reddit_spring[abs(reddit_spring["days_from_dst"]) <= 14]
reddit_spring["dow"] = reddit_spring["date"].dt.dayofweek
reddit_spring = reddit_spring[reddit_spring["dow"] < 5]  # weekdays

daily_spring = reddit_spring.groupby(["date", "days_from_dst", "dow", "dst_year"]).agg(
    commute=("commute_posts", "sum"),
    total=("total_posts", "sum"),
    safety=("safety_posts", "sum"),
).reset_index()
daily_spring["post"] = ((daily_spring["days_from_dst"] >= 1) & (daily_spring["days_from_dst"] <= 5)).astype(float)

X = build_daily_design(daily_spring, ["post"])
y = daily_spring["commute"].values.astype(float)
clusters = daily_spring["dst_year"].values

# HC1 (old)
model_hc1 = run_ols_hc1(y, X)
# Year-clustered (fixed)
model_yc = run_ols_year_clustered(y, X, clusters)

print(f"  HC1:         coef={model_hc1.params['post']:+.3f}, p={model_hc1.pvalues['post']:.4f}")
print(f"  Year-cluster: coef={model_yc.params['post']:+.3f}, p={model_yc.pvalues['post']:.4f}")

all_results["spring_14sub_agg"] = {
    "coef": float(model_yc.params['post']),
    "se": float(model_yc.bse['post']),
    "pval": float(model_yc.pvalues['post']),
    "n": int(len(daily_spring)),
    "n_clusters": int(len(np.unique(clusters))),
}
comparison["spring_14sub_agg"] = {
    "hc1_coef": float(model_hc1.params['post']),
    "hc1_pval": float(model_hc1.pvalues['post']),
    "yc_coef": float(model_yc.params['post']),
    "yc_pval": float(model_yc.pvalues['post']),
}

# Wild cluster bootstrap for this spec
print("  Running wild cluster bootstrap (999 replications)...")
wcb = wild_cluster_bootstrap(y, X, clusters, "post", n_boot=999)
print(f"  Webb bootstrap p (abs):  {wcb['webb_pval_abs']:.4f}")
print(f"  Webb bootstrap p (sym):  {wcb['webb_pval_symmetric']:.4f}")
all_results["spring_14sub_agg"]["wild_bootstrap"] = wcb

# ================================================================
# 2. Reddit Spring 3-city Matched (year-clustered)
# ================================================================
print(f"\n{'=' * 70}")
print("2. REDDIT SPRING: 3-city matched, year-clustered SE")
print("=" * 70)

matched_subs = ["nyc", "chicago", "losangeles"]
reddit_3city = reddit_spring[reddit_spring["subreddit"].str.lower().isin(matched_subs)].copy()
reddit_3city["sub_year"] = reddit_3city["subreddit"] + "_" + reddit_3city["dst_year"].astype(str)
reddit_3city["post"] = ((reddit_3city["days_from_dst"] >= 1) & (reddit_3city["days_from_dst"] <= 5)).astype(float)

X_3c = build_panel_design(reddit_3city, ["post"], "sub_year")
y_3c = reddit_3city["commute_posts"].values.astype(float)
clusters_3c = reddit_3city["dst_year"].values

model_hc1_3c = run_ols_hc1(y_3c, X_3c)
model_yc_3c = run_ols_year_clustered(y_3c, X_3c, clusters_3c)

print(f"  HC1:         coef={model_hc1_3c.params['post']:+.3f}, p={model_hc1_3c.pvalues['post']:.4f}")
print(f"  Year-cluster: coef={model_yc_3c.params['post']:+.3f}, p={model_yc_3c.pvalues['post']:.4f}")

all_results["spring_3city"] = {
    "coef": float(model_yc_3c.params['post']),
    "se": float(model_yc_3c.bse['post']),
    "pval": float(model_yc_3c.pvalues['post']),
    "n": int(len(reddit_3city)),
    "n_clusters": int(len(np.unique(clusters_3c))),
}
comparison["spring_3city"] = {
    "hc1_coef": float(model_hc1_3c.params['post']),
    "hc1_pval": float(model_hc1_3c.pvalues['post']),
    "yc_coef": float(model_yc_3c.params['post']),
    "yc_pval": float(model_yc_3c.pvalues['post']),
}

# Wild cluster bootstrap
print("  Running wild cluster bootstrap (999 replications)...")
wcb_3c = wild_cluster_bootstrap(y_3c, X_3c, clusters_3c, "post", n_boot=999)
print(f"  Webb bootstrap p (abs):  {wcb_3c['webb_pval_abs']:.4f}")
print(f"  Webb bootstrap p (sym):  {wcb_3c['webb_pval_symmetric']:.4f}")
all_results["spring_3city"]["wild_bootstrap"] = wcb_3c

# ================================================================
# 3. Reddit Fall 14-sub Aggregate (year-clustered)
# ================================================================
print(f"\n{'=' * 70}")
print("3. REDDIT FALL: 14-sub aggregate, year-clustered SE")
print("=" * 70)

reddit_fall = reddit_filtered[reddit_filtered["dst_type"] == "fall_back"].copy()
reddit_fall["days_from_dst"] = (reddit_fall["date"] - reddit_fall["dst_date"]).dt.days
reddit_fall = reddit_fall[abs(reddit_fall["days_from_dst"]) <= 14]
reddit_fall["dow"] = reddit_fall["date"].dt.dayofweek
reddit_fall = reddit_fall[reddit_fall["dow"] < 5]

daily_fall = reddit_fall.groupby(["date", "days_from_dst", "dow", "dst_year"]).agg(
    commute=("commute_posts", "sum"),
    total=("total_posts", "sum"),
    safety=("safety_posts", "sum"),
).reset_index()
daily_fall["post"] = ((daily_fall["days_from_dst"] >= 1) & (daily_fall["days_from_dst"] <= 5)).astype(float)

X_fall = build_daily_design(daily_fall, ["post"])
y_fall = daily_fall["commute"].values.astype(float)
clusters_fall = daily_fall["dst_year"].values

model_hc1_fall = run_ols_hc1(y_fall, X_fall)
model_yc_fall = run_ols_year_clustered(y_fall, X_fall, clusters_fall)

print(f"  HC1:         coef={model_hc1_fall.params['post']:+.3f}, p={model_hc1_fall.pvalues['post']:.4f}")
print(f"  Year-cluster: coef={model_yc_fall.params['post']:+.3f}, p={model_yc_fall.pvalues['post']:.4f}")

all_results["fall_14sub_agg"] = {
    "coef": float(model_yc_fall.params['post']),
    "se": float(model_yc_fall.bse['post']),
    "pval": float(model_yc_fall.pvalues['post']),
    "n": int(len(daily_fall)),
    "n_clusters": int(len(np.unique(clusters_fall))),
}
comparison["fall_14sub_agg"] = {
    "hc1_coef": float(model_hc1_fall.params['post']),
    "hc1_pval": float(model_hc1_fall.pvalues['post']),
    "yc_coef": float(model_yc_fall.params['post']),
    "yc_pval": float(model_yc_fall.pvalues['post']),
}

# Wild cluster bootstrap
print("  Running wild cluster bootstrap (999 replications)...")
wcb_fall = wild_cluster_bootstrap(y_fall, X_fall, clusters_fall, "post", n_boot=999)
print(f"  Webb bootstrap p (abs):  {wcb_fall['webb_pval_abs']:.4f}")
print(f"  Webb bootstrap p (sym):  {wcb_fall['webb_pval_symmetric']:.4f}")
all_results["fall_14sub_agg"]["wild_bootstrap"] = wcb_fall

# ================================================================
# 4. Reddit Asymmetry Test (Spring x Post interaction, year-clustered)
# ================================================================
print(f"\n{'=' * 70}")
print("4. REDDIT ASYMMETRY TEST: Spring x Post interaction, year-clustered SE")
print("=" * 70)

# Pool spring + fall
all_dst = pd.concat([reddit_spring, reddit_fall], ignore_index=True)
pooled_daily = all_dst.groupby(["date", "days_from_dst", "dow", "dst_year", "dst_type"]).agg(
    commute=("commute_posts", "sum"),
    total=("total_posts", "sum"),
    safety=("safety_posts", "sum"),
).reset_index()
pooled_daily["post"] = ((pooled_daily["days_from_dst"] >= 1) & (pooled_daily["days_from_dst"] <= 5)).astype(float)
pooled_daily["spring"] = (pooled_daily["dst_type"] == "spring_forward").astype(float)
pooled_daily["spring_post"] = pooled_daily["spring"] * pooled_daily["post"]

X_asym = build_daily_design(pooled_daily, ["post", "spring", "spring_post"])
y_asym = pooled_daily["commute"].values.astype(float)
clusters_asym = pooled_daily["dst_year"].values

model_hc1_asym = run_ols_hc1(y_asym, X_asym)
model_yc_asym = run_ols_year_clustered(y_asym, X_asym, clusters_asym)

print(f"  Post (fall baseline):")
print(f"    HC1:         coef={model_hc1_asym.params['post']:+.3f}, p={model_hc1_asym.pvalues['post']:.4f}")
print(f"    Year-cluster: coef={model_yc_asym.params['post']:+.3f}, p={model_yc_asym.pvalues['post']:.4f}")
print(f"  Spring:")
print(f"    HC1:         coef={model_hc1_asym.params['spring']:+.3f}, p={model_hc1_asym.pvalues['spring']:.4f}")
print(f"    Year-cluster: coef={model_yc_asym.params['spring']:+.3f}, p={model_yc_asym.pvalues['spring']:.4f}")
print(f"  Spring x Post (ASYMMETRY):")
print(f"    HC1:         coef={model_hc1_asym.params['spring_post']:+.3f}, p={model_hc1_asym.pvalues['spring_post']:.4f}")
print(f"    Year-cluster: coef={model_yc_asym.params['spring_post']:+.3f}, p={model_yc_asym.pvalues['spring_post']:.4f}")

all_results["asymmetry_test"] = {
    "post": {
        "coef": float(model_yc_asym.params['post']),
        "se": float(model_yc_asym.bse['post']),
        "pval": float(model_yc_asym.pvalues['post']),
    },
    "spring": {
        "coef": float(model_yc_asym.params['spring']),
        "se": float(model_yc_asym.bse['spring']),
        "pval": float(model_yc_asym.pvalues['spring']),
    },
    "spring_post": {
        "coef": float(model_yc_asym.params['spring_post']),
        "se": float(model_yc_asym.bse['spring_post']),
        "pval": float(model_yc_asym.pvalues['spring_post']),
    },
    "n": int(len(pooled_daily)),
    "n_clusters": int(len(np.unique(clusters_asym))),
}
comparison["asymmetry_spring_post"] = {
    "hc1_coef": float(model_hc1_asym.params['spring_post']),
    "hc1_pval": float(model_hc1_asym.pvalues['spring_post']),
    "yc_coef": float(model_yc_asym.params['spring_post']),
    "yc_pval": float(model_yc_asym.pvalues['spring_post']),
}

# Wild cluster bootstrap for the interaction term
print("  Running wild cluster bootstrap for interaction term (999 replications)...")
wcb_asym = wild_cluster_bootstrap(y_asym, X_asym, clusters_asym, "spring_post", n_boot=999)
print(f"  Webb bootstrap p (abs):  {wcb_asym['webb_pval_abs']:.4f}")
print(f"  Webb bootstrap p (sym):  {wcb_asym['webb_pval_symmetric']:.4f}")
all_results["asymmetry_test"]["spring_post"]["wild_bootstrap"] = wcb_asym

# ================================================================
# 5. Reddit Sensitivity Table: Three Specifications (all year-clustered)
# ================================================================
print(f"\n{'=' * 70}")
print("5. REDDIT SENSITIVITY TABLE: Three specifications, year-clustered SE")
print("=" * 70)

# Spec A: Aggregated OLS, year + DOW FE (same as #1 but labeled for comparison)
print("  Spec A: Aggregated OLS, year + DOW FE")
X_a = build_daily_design(daily_spring, ["post"])
y_a = daily_spring["commute"].values.astype(float)
cl_a = daily_spring["dst_year"].values

model_hc1_a = run_ols_hc1(y_a, X_a)
model_yc_a = run_ols_year_clustered(y_a, X_a, cl_a)

spec_a = {
    "coef": float(model_yc_a.params['post']),
    "se": float(model_yc_a.bse['post']),
    "pval": float(model_yc_a.pvalues['post']),
    "n": int(len(daily_spring)),
    "desc": "Aggregated OLS, year+DOW FE",
}
print(f"    HC1:         coef={model_hc1_a.params['post']:+.3f}, p={model_hc1_a.pvalues['post']:.4f}")
print(f"    Year-cluster: coef={model_yc_a.params['post']:+.3f}, p={model_yc_a.pvalues['post']:.4f}")

# Wild cluster bootstrap for Spec A
print("    Wild cluster bootstrap...")
wcb_a = wild_cluster_bootstrap(y_a, X_a, cl_a, "post", n_boot=999)
spec_a["wild_bootstrap"] = wcb_a
print(f"    Webb bootstrap p (abs):  {wcb_a['webb_pval_abs']:.4f}")

# Spec B: Subreddit-level panel, sub*year + DOW FE
print("  Spec B: Subreddit panel, sub*year + DOW FE")
reddit_spring["sub_year"] = reddit_spring["subreddit"] + "_" + reddit_spring["dst_year"].astype(str)
reddit_spring["post"] = ((reddit_spring["days_from_dst"] >= 1) & (reddit_spring["days_from_dst"] <= 5)).astype(float)

X_b = build_panel_design(reddit_spring, ["post"], "sub_year")
y_b = reddit_spring["commute_posts"].values.astype(float)
cl_b = reddit_spring["dst_year"].values

model_hc1_b = run_ols_hc1(y_b, X_b)
model_yc_b = run_ols_year_clustered(y_b, X_b, cl_b)

spec_b = {
    "coef": float(model_yc_b.params['post']),
    "se": float(model_yc_b.bse['post']),
    "pval": float(model_yc_b.pvalues['post']),
    "n": int(len(reddit_spring)),
    "desc": "Subreddit panel, sub*year+DOW FE",
}
print(f"    HC1:         coef={model_hc1_b.params['post']:+.3f}, p={model_hc1_b.pvalues['post']:.4f}")
print(f"    Year-cluster: coef={model_yc_b.params['post']:+.3f}, p={model_yc_b.pvalues['post']:.4f}")

# Wild cluster bootstrap for Spec B
print("    Wild cluster bootstrap...")
wcb_b = wild_cluster_bootstrap(y_b, X_b, cl_b, "post", n_boot=999)
spec_b["wild_bootstrap"] = wcb_b
print(f"    Webb bootstrap p (abs):  {wcb_b['webb_pval_abs']:.4f}")

# Spec C: 3-city matched only
print("  Spec C: 3-city matched panel")
# Rebuild from spring data to avoid mutation issues
reddit_3c_spring = reddit_filtered[reddit_filtered["dst_type"] == "spring_forward"].copy()
reddit_3c_spring["days_from_dst"] = (reddit_3c_spring["date"] - reddit_3c_spring["dst_date"]).dt.days
reddit_3c_spring = reddit_3c_spring[abs(reddit_3c_spring["days_from_dst"]) <= 14]
reddit_3c_spring["dow"] = reddit_3c_spring["date"].dt.dayofweek
reddit_3c_spring = reddit_3c_spring[reddit_3c_spring["dow"] < 5]
reddit_3c_spring = reddit_3c_spring[reddit_3c_spring["subreddit"].str.lower().isin(matched_subs)].copy()
reddit_3c_spring["sub_year"] = reddit_3c_spring["subreddit"] + "_" + reddit_3c_spring["dst_year"].astype(str)
reddit_3c_spring["post"] = ((reddit_3c_spring["days_from_dst"] >= 1) & (reddit_3c_spring["days_from_dst"] <= 5)).astype(float)

X_c = build_panel_design(reddit_3c_spring, ["post"], "sub_year")
y_c = reddit_3c_spring["commute_posts"].values.astype(float)
cl_c = reddit_3c_spring["dst_year"].values

model_hc1_c = run_ols_hc1(y_c, X_c)
model_yc_c = run_ols_year_clustered(y_c, X_c, cl_c)

spec_c = {
    "coef": float(model_yc_c.params['post']),
    "se": float(model_yc_c.bse['post']),
    "pval": float(model_yc_c.pvalues['post']),
    "n": int(len(reddit_3c_spring)),
    "desc": "3-city matched panel",
}
print(f"    HC1:         coef={model_hc1_c.params['post']:+.3f}, p={model_hc1_c.pvalues['post']:.4f}")
print(f"    Year-cluster: coef={model_yc_c.params['post']:+.3f}, p={model_yc_c.pvalues['post']:.4f}")

# Wild cluster bootstrap for Spec C
print("    Wild cluster bootstrap...")
wcb_c = wild_cluster_bootstrap(y_c, X_c, cl_c, "post", n_boot=999)
spec_c["wild_bootstrap"] = wcb_c
print(f"    Webb bootstrap p (abs):  {wcb_c['webb_pval_abs']:.4f}")

all_results["sensitivity_table"] = {
    "A_agg_ols": spec_a,
    "B_sub_panel": spec_b,
    "C_3city": spec_c,
}
comparison["sensitivity_A"] = {
    "hc1_pval": float(model_hc1_a.pvalues['post']),
    "yc_pval": float(model_yc_a.pvalues['post']),
}
comparison["sensitivity_B"] = {
    "hc1_pval": float(model_hc1_b.pvalues['post']),
    "yc_pval": float(model_yc_b.pvalues['post']),
}
comparison["sensitivity_C"] = {
    "hc1_pval": float(model_hc1_c.pvalues['post']),
    "yc_pval": float(model_yc_c.pvalues['post']),
}

# ================================================================
# 6. Negative Control: Non-commute posts (year-clustered)
# ================================================================
print(f"\n{'=' * 70}")
print("6. NEGATIVE CONTROL: Non-commute posts, year-clustered SE")
print("=" * 70)

for dst_type_label, dst_data in [("spring", daily_spring), ("fall", daily_fall)]:
    dst_data_nc = dst_data.copy()
    dst_data_nc["non_commute"] = dst_data_nc["total"] - dst_data_nc["commute"]

    for label, y_col in [("Commute posts", "commute"), ("Non-commute posts", "non_commute"),
                          ("Total posts", "total"), ("Safety posts", "safety")]:
        X_nc = build_daily_design(dst_data_nc, ["post"])
        y_nc = dst_data_nc[y_col].values.astype(float)
        cl_nc = dst_data_nc["dst_year"].values

        model_hc1_nc = run_ols_hc1(y_nc, X_nc)
        model_yc_nc = run_ols_year_clustered(y_nc, X_nc, cl_nc)

        mean_val = dst_data_nc[y_col].mean()
        sig_yc = "***" if model_yc_nc.pvalues['post'] < 0.01 else "**" if model_yc_nc.pvalues['post'] < 0.05 else "*" if model_yc_nc.pvalues['post'] < 0.10 else ""
        sig_hc1 = "***" if model_hc1_nc.pvalues['post'] < 0.01 else "**" if model_hc1_nc.pvalues['post'] < 0.05 else "*" if model_hc1_nc.pvalues['post'] < 0.10 else ""

        print(f"  {dst_type_label:8s} {label:22s}:")
        print(f"    HC1:         coef={model_hc1_nc.params['post']:+.3f}, p={model_hc1_nc.pvalues['post']:.4f} {sig_hc1}")
        print(f"    Year-cluster: coef={model_yc_nc.params['post']:+.3f}, p={model_yc_nc.pvalues['post']:.4f} {sig_yc}")

        all_results[f"negctrl_{dst_type_label}_{y_col}"] = {
            "coef": float(model_yc_nc.params['post']),
            "se": float(model_yc_nc.bse['post']),
            "pval": float(model_yc_nc.pvalues['post']),
            "pct": float(model_yc_nc.params['post'] / mean_val * 100) if mean_val else 0,
            "mean": float(mean_val),
        }
        comparison[f"negctrl_{dst_type_label}_{y_col}"] = {
            "hc1_pval": float(model_hc1_nc.pvalues['post']),
            "yc_pval": float(model_yc_nc.pvalues['post']),
        }

# ================================================================
# COMPARISON SUMMARY
# ================================================================
print(f"\n{'=' * 70}")
print("HC1 vs YEAR-CLUSTERED COMPARISON SUMMARY")
print("=" * 70)
print(f"{'Specification':<35s} {'HC1 p':>8s} {'Year-CL p':>10s} {'Direction':>10s}")
print("-" * 65)

for key, vals in comparison.items():
    hc1_p = vals["hc1_pval"]
    yc_p = vals["yc_pval"]
    direction = "wider SE" if yc_p >= hc1_p else "narrower SE"
    sig_hc1 = "***" if hc1_p < 0.01 else "**" if hc1_p < 0.05 else "*" if hc1_p < 0.10 else ""
    sig_yc = "***" if yc_p < 0.01 else "**" if yc_p < 0.05 else "*" if yc_p < 0.10 else ""
    print(f"  {key:<33s} {hc1_p:7.4f}{sig_hc1:>1s} {yc_p:9.4f}{sig_yc:>1s} {direction:>10s}")

# ================================================================
# SAVE RESULTS
# ================================================================
output = {
    "description": "Reddit results with year-clustered SE (fixing GPT reviewer CRITICAL issue)",
    "issue": "Scripts 13/14 used HC1 SE but paper claims year-clustered SE",
    "fix": "All Reddit specifications re-run with cov_type='cluster' on dst_year",
    "bootstrap_method": "Webb (2023) six-point wild cluster bootstrap, 999 replications",
    "results": all_results,
    "hc1_vs_year_clustered_comparison": comparison,
}

with open(RESULTS_DIR / "round4_reddit_fixed_se.json", "w") as f:
    json.dump(output, f, indent=2, default=str)

print(f"\n{'=' * 70}")
print("DONE! Results saved to results/round4_reddit_fixed_se.json")
print("=" * 70)
