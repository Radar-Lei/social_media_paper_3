"""Generate publication-quality figures for DST RDD paper."""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import json
from pathlib import Path

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'axes.spines.top': False,
    'axes.spines.right': False,
})

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Load results
with open(RESULTS_DIR / "enhanced_results.json") as f:
    results = json.load(f)

es_df = pd.read_csv(RESULTS_DIR / "event_study_coefs.csv")
bw_df = pd.read_csv(RESULTS_DIR / "bandwidth_sensitivity_enhanced.csv")

# ========== Figure 1: Event Study (Crash) ==========
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

days = es_df["day"].values
crash_diff = es_df["crash_diff"].values
crash_ci_l = es_df["crash_ci_l"].values
crash_ci_u = es_df["crash_ci_u"].values

# Crash panel
ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
ax1.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.7, label='DST Transition')
ax1.fill_between(days, crash_ci_l, crash_ci_u, alpha=0.2, color='#2166AC')
ax1.plot(days, crash_diff, 'o-', color='#2166AC', markersize=4, linewidth=1.5, label='Crash effect')
ax1.set_xlabel('Days from DST Transition')
ax1.set_ylabel('Difference from Reference Day (Day -1)')
ax1.set_title('(a) Traffic Crashes')
ax1.legend(frameon=False, loc='upper left')
ax1.set_xlim(-8, 15)

# Reddit panel
reddit_diff = es_df["reddit_diff"].values
reddit_ci_l = es_df["reddit_ci_l"].values
reddit_ci_u = es_df["reddit_ci_u"].values

ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.5, alpha=0.5)
ax2.axvline(x=0, color='red', linestyle='--', linewidth=1, alpha=0.7, label='DST Transition')
ax2.fill_between(days, reddit_ci_l, reddit_ci_u, alpha=0.2, color='#B2182B')
ax2.plot(days, reddit_diff, 's-', color='#B2182B', markersize=4, linewidth=1.5, label='Reddit commute')
ax2.set_xlabel('Days from DST Transition')
ax2.set_ylabel('Difference from Reference Day (Day -1)')
ax2.set_title('(b) Reddit Commute Posts')
ax2.legend(frameon=False, loc='upper left')
ax2.set_xlim(-8, 15)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig1_event_study.pdf")
fig.savefig(FIGURES_DIR / "fig1_event_study.png")
plt.close()
print("Fig 1: Event study saved")

# ========== Figure 2: Bandwidth Sensitivity ==========
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

bws = bw_df["bw"].values
crash_coefs = bw_df["crash_coef"].values
reddit_coefs = bw_df["reddit_coef"].values
crash_pvals = bw_df["crash_pval"].values
reddit_pvals = bw_df["reddit_pval"].values

# Crash
colors_c = ['#2166AC' if p < 0.10 else '#AACBE3' for p in crash_pvals]
ax1.bar(bws, crash_coefs, width=2, color=colors_c, edgecolor='#2166AC', linewidth=0.5)
ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
ax1.set_xlabel('Bandwidth (days)')
ax1.set_ylabel('DiD Coefficient')
ax1.set_title('(a) Crash Effect by Bandwidth')
for i, (bw, c, p) in enumerate(zip(bws, crash_coefs, crash_pvals)):
    sig = "**" if p<0.05 else "*" if p<0.10 else ""
    ax1.text(bw, c + 1, f'p={p:.3f}{sig}', ha='center', fontsize=7)

# Reddit
colors_r = ['#B2182B' if p < 0.10 else '#F4A582' for p in reddit_pvals]
ax2.bar(bws, reddit_coefs, width=2, color=colors_r, edgecolor='#B2182B', linewidth=0.5)
ax2.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
ax2.set_xlabel('Bandwidth (days)')
ax2.set_ylabel('DiD Coefficient')
ax2.set_title('(b) Reddit Effect by Bandwidth')
for i, (bw, c, p) in enumerate(zip(bws, reddit_coefs, reddit_pvals)):
    sig = "**" if p<0.05 else "*" if p<0.10 else ""
    ax2.text(bw, c + 0.2, f'p={p:.3f}{sig}', ha='center', fontsize=7)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig2_bandwidth_sensitivity.pdf")
fig.savefig(FIGURES_DIR / "fig2_bandwidth_sensitivity.png")
plt.close()
print("Fig 2: Bandwidth sensitivity saved")

# ========== Figure 3: Spring vs Fall Comparison ==========
fig, ax = plt.subplots(figsize=(8, 5))

categories = ['Total\nCrashes', 'AM\nCrashes', 'Reddit\nCommute']
spring_vals = [
    results["spring_total_crashes"]["coef"],
    results["spring_am_crashes"]["coef"],
    results["spring_reddit_commute"]["coef"],
]
fall_vals = [
    results["fall_total_crashes"]["coef"],
    results["fall_am_crashes"]["coef"],
    results["fall_reddit_commute"]["coef"],
]
spring_pvals = [
    results["spring_total_crashes"]["pval"],
    results["spring_am_crashes"]["pval"],
    results["spring_reddit_commute"]["pval"],
]
fall_pvals = [
    results["fall_total_crashes"]["pval"],
    results["fall_am_crashes"]["pval"],
    results["fall_reddit_commute"]["pval"],
]

x = np.arange(len(categories))
width = 0.35

bars1 = ax.bar(x - width/2, spring_vals, width, label='Spring Forward',
               color='#D32F2F', alpha=0.8, edgecolor='#B71C1C')
bars2 = ax.bar(x + width/2, fall_vals, width, label='Fall Back',
               color='#1976D2', alpha=0.8, edgecolor='#0D47A1')

ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
ax.set_ylabel('DiD Coefficient (post week1 vs pre)')
ax.set_title('Spring Forward vs Fall Back: Crash and Discourse Effects')
ax.set_xticks(x)
ax.set_xticklabels(categories)
ax.legend(frameon=False)

# Add significance stars
for i, (sv, sp) in enumerate(zip(spring_vals, spring_pvals)):
    sig = "***" if sp<0.01 else "**" if sp<0.05 else "*" if sp<0.10 else ""
    if sig:
        y = sv + (2 if sv > 0 else -2)
        ax.text(i - width/2, y, sig, ha='center', fontsize=10, fontweight='bold', color='#D32F2F')

for i, (fv, fp) in enumerate(zip(fall_vals, fall_pvals)):
    sig = "***" if fp<0.01 else "**" if fp<0.05 else "*" if fp<0.10 else ""
    if sig:
        y = fv + (-2 if fv < 0 else 2)
        ax.text(i + width/2, y, sig, ha='center', fontsize=10, fontweight='bold', color='#1976D2')

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig3_spring_vs_fall.pdf")
fig.savefig(FIGURES_DIR / "fig3_spring_vs_fall.png")
plt.close()
print("Fig 3: Spring vs Fall saved")

# ========== Figure 4: City Heterogeneity ==========
fig, ax = plt.subplots(figsize=(6, 4))

city_res = results["city_heterogeneity"]
cities = list(city_res.keys())
coefs = [city_res[c]["coef"] for c in cities]
pcts = [city_res[c]["pct"] for c in cities]
pvals = [city_res[c]["pval"] for c in cities]

colors = ['#2166AC' if p < 0.10 else '#AACBE3' for p in pvals]
bars = ax.barh(cities, coefs, color=colors, edgecolor='#2166AC', height=0.5)

ax.axvline(x=0, color='gray', linestyle='-', linewidth=0.5)
ax.set_xlabel('DiD Coefficient (crashes/day)')
ax.set_title('City-Level DST Spring Forward Effect on Crashes')

for i, (c, coef, pct, pv) in enumerate(zip(cities, coefs, pcts, pvals)):
    sig = "**" if pv<0.05 else "*" if pv<0.10 else ""
    ax.text(coef + 0.5, i, f'{pct:+.1f}% (p={pv:.3f}){sig}', va='center', fontsize=9)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig4_city_heterogeneity.pdf")
fig.savefig(FIGURES_DIR / "fig4_city_heterogeneity.png")
plt.close()
print("Fig 4: City heterogeneity saved")

# ========== Figure 5: Discourse/Crash Ratio Visualization ==========
fig, ax = plt.subplots(figsize=(6, 4))

ratio_data = results["ratio"]
labels = ['Traffic Crashes\n(Administrative Data)', 'Reddit Commute Posts\n(Social Media)']
effect_sizes = [ratio_data["crash_pct"], ratio_data["reddit_pct"]]
colors = ['#2166AC', '#B2182B']

bars = ax.bar(labels, effect_sizes, color=colors, width=0.5, edgecolor='black', linewidth=0.5)
ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
ax.set_ylabel('Effect Size (% change)')
ax.set_title(f'Discourse/Crash Response Ratio = {ratio_data["ratio"]:.2f}')

for bar, val in zip(bars, effect_sizes):
    ax.text(bar.get_x() + bar.get_width()/2, val + 0.1,
            f'{val:+.2f}%', ha='center', fontsize=10, fontweight='bold')

# Add ratio annotation
ax.annotate(f'Ratio = {ratio_data["ratio"]:.2f}\n(Discourse amplifies\nby {(ratio_data["ratio"]-1)*100:.0f}%)',
            xy=(0.5, max(effect_sizes)*0.7), xycoords=('axes fraction', 'data'),
            fontsize=10, ha='center',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', edgecolor='orange'))

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig5_ratio.pdf")
fig.savefig(FIGURES_DIR / "fig5_ratio.png")
plt.close()
print("Fig 5: Ratio saved")

print(f"\nAll figures saved to {FIGURES_DIR}")
for f in sorted(FIGURES_DIR.glob("fig*")):
    print(f"  {f.name}")
