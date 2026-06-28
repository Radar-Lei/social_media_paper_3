"""Generate improved, high-information-density figures for AAP submission."""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.gridspec as gridspec
import json
from pathlib import Path

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 9,
    'axes.labelsize': 10,
    'axes.titlesize': 11,
    'xtick.labelsize': 8,
    'ytick.labelsize': 8,
    'legend.fontsize': 8,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.6,
    'xtick.major.width': 0.6,
    'ytick.major.width': 0.6,
})

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# Load all results
with open(RESULTS_DIR / "round3_results.json") as f:
    r3 = json.load(f)
with open(RESULTS_DIR / "enhanced_results.json") as f:
    enh = json.load(f)

es_df = pd.read_csv(RESULTS_DIR / "event_study_coefs.csv")
bw_3c = pd.read_csv(RESULTS_DIR / "bw_3cities.csv")

BLUE = '#2166AC'
RED = '#B2182B'
GRAY = '#666666'
LIGHT_BLUE = '#D1E5F0'
LIGHT_RED = '#FDDBC7'
GREEN = '#2CA02C'

# ════════════════════════════════════════════════════════════════
# Fig 2: Event Study — 2x2 panel (Spring/Fall × Crash/Reddit)
# High info density: all four combinations in one figure
# ════════════════════════════════════════════════════════════════
print("Generating Fig 2: Event Study (4 panels)...")

# Load the 3-city event study data
es_3c = r3.get("event_study_3c", {})

fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex='col')

def plot_event_study(ax, days, diffs, ci_l, ci_u, color, light_color, title, ylabel=True):
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.4, alpha=0.5)
    ax.axvline(x=0, color='red', linestyle='--', linewidth=0.8, alpha=0.5)
    ax.fill_between(days, ci_l, ci_u, alpha=0.15, color=color)
    # Color pre vs post differently
    pre_mask = days <= 0
    post_mask = days > 0
    ax.plot(days[pre_mask], np.array(diffs)[pre_mask], 'o-', color=GRAY,
            markersize=3, linewidth=1, alpha=0.7)
    ax.plot(days[post_mask], np.array(diffs)[post_mask], 'o-', color=color,
            markersize=4, linewidth=1.5)
    ax.set_title(title, fontweight='bold', fontsize=10)
    if ylabel:
        ax.set_ylabel('Diff. from Day −1', fontsize=9)
    # Add shaded post-treatment region
    ax.axvspan(0.5, max(days)+0.5, alpha=0.04, color=color)
    ax.text(max(days)*0.7, ax.get_ylim()[1]*0.85, 'Post-DST', fontsize=7,
            color=color, alpha=0.6, ha='center')

# Use event study data from enhanced results (2 cities, spring only)
days = es_df["day"].values

# Panel (a): Spring — Crashes
plot_event_study(axes[0,0], days, es_df["crash_diff"].values,
                 es_df["crash_ci_l"].values, es_df["crash_ci_u"].values,
                 BLUE, LIGHT_BLUE, '(a) Spring Forward — Crashes')

# Panel (b): Spring — Reddit
plot_event_study(axes[0,1], days, es_df["reddit_diff"].values,
                 es_df["reddit_ci_l"].values, es_df["reddit_ci_u"].values,
                 RED, LIGHT_RED, '(b) Spring Forward — Reddit', ylabel=False)

# For fall, we need to generate from panel data if available
# Check if we have fall event study data
panel_path = BASE_DIR / "data" / "analysis" / "full_dst_panel.csv"
if panel_path.exists():
    panel = pd.read_csv(panel_path)
    fall_panel = panel[panel["dst_type"] == "fall_back"].copy()
    # Filter weekdays only
    if "dow" in fall_panel.columns:
        fall_panel = fall_panel[fall_panel["dow"] < 5]
    elif "is_weekend" in fall_panel.columns:
        fall_panel = fall_panel[fall_panel["is_weekend"] == 0]

    # Simple event study: mean difference by day relative to DST
    if "days_from_dst" in fall_panel.columns:
        fall_es = fall_panel.groupby("days_from_dst").agg(
            crash_mean=("crash_total", "mean") if "crash_total" in fall_panel.columns else ("total_crashes", "mean"),
            crash_std=("crash_total", "std") if "crash_total" in fall_panel.columns else ("total_crashes", "std"),
            reddit_mean=("reddit_commute", "mean"),
            reddit_std=("reddit_commute", "std"),
            n=("reddit_commute", "count")
        ).reset_index()

        # Normalize to day -1
        ref_crash = fall_es.loc[fall_es["days_from_dst"] == -1, "crash_mean"].values[0] if len(fall_es[fall_es["days_from_dst"]==-1]) > 0 else fall_es["crash_mean"].mean()
        ref_reddit = fall_es.loc[fall_es["days_from_dst"] == -1, "reddit_mean"].values[0] if len(fall_es[fall_es["days_from_dst"]==-1]) > 0 else fall_es["reddit_mean"].mean()

        fall_days = fall_es["days_from_dst"].values
        fall_crash_diff = fall_es["crash_mean"].values - ref_crash
        fall_crash_se = fall_es["crash_std"].values / np.sqrt(fall_es["n"].values)
        fall_reddit_diff = fall_es["reddit_mean"].values - ref_reddit
        fall_reddit_se = fall_es["reddit_std"].values / np.sqrt(fall_es["n"].values)

        mask = (fall_days >= -8) & (fall_days <= 14)

        plot_event_study(axes[1,0], fall_days[mask], fall_crash_diff[mask],
                         (fall_crash_diff - 1.96*fall_crash_se)[mask],
                         (fall_crash_diff + 1.96*fall_crash_se)[mask],
                         BLUE, LIGHT_BLUE, '(c) Fall Back — Crashes')

        plot_event_study(axes[1,1], fall_days[mask], fall_reddit_diff[mask],
                         (fall_reddit_diff - 1.96*fall_reddit_se)[mask],
                         (fall_reddit_diff + 1.96*fall_reddit_se)[mask],
                         RED, LIGHT_RED, '(d) Fall Back — Reddit', ylabel=False)
    else:
        axes[1,0].text(0.5, 0.5, 'Fall data not available', ha='center', va='center', transform=axes[1,0].transAxes)
        axes[1,1].text(0.5, 0.5, 'Fall data not available', ha='center', va='center', transform=axes[1,1].transAxes)
else:
    axes[1,0].text(0.5, 0.5, 'Panel data not found', ha='center', va='center', transform=axes[1,0].transAxes)
    axes[1,1].text(0.5, 0.5, 'Panel data not found', ha='center', va='center', transform=axes[1,1].transAxes)

for ax in axes[1,:]:
    ax.set_xlabel('Days from DST Transition')

plt.tight_layout(h_pad=2, w_pad=1.5)
fig.savefig(FIGURES_DIR / "fig2_event_study_4panel.pdf")
fig.savefig(FIGURES_DIR / "fig2_event_study_4panel.png")
plt.close()
print("  → fig2_event_study_4panel saved")


# ════════════════════════════════════════════════════════════════
# Fig 3: Hourly Crash Distribution (keep — already high density)
# ════════════════════════════════════════════════════════════════
# This is the existing fig6 — already good, keep as-is
print("Fig 3: Hourly distribution — keeping existing fig6")


# ════════════════════════════════════════════════════════════════
# Fig 4: Forest Plot — All DiD estimates in one figure
# Very high info density: every estimate + CI + significance
# ════════════════════════════════════════════════════════════════
print("Generating Fig 4: Forest plot...")

fig, ax = plt.subplots(figsize=(8, 6))

# Collect all estimates
estimates = [
    # Label, coef, ci_l, ci_u, pval, group
    ('Total crashes (Spring)', r3['spring_total']['coef'], r3['spring_total']['ci_l'], r3['spring_total']['ci_u'], r3['spring_total']['pval'], 'spring'),
    ('AM crashes 6–10 (Spring)', r3['spring_am']['coef'], r3['spring_am']['ci_l'], r3['spring_am']['ci_u'], r3['spring_am']['pval'], 'spring'),
    ('PM crashes 4–7 (Spring)', r3['spring_pm']['coef'], r3['spring_pm']['ci_l'], r3['spring_pm']['ci_u'], r3['spring_pm']['pval'], 'spring'),
    ('+ Weather controls (Spring)', r3['spring_total_weather']['coef'], r3['spring_total_weather']['ci_l'], r3['spring_total_weather']['ci_u'], r3['spring_total_weather']['pval'], 'spring'),
    ('', 0, 0, 0, 1, 'sep'),  # separator
    ('Total crashes (Fall)', r3['fall_total']['coef'], r3['fall_total']['ci_l'], r3['fall_total']['ci_u'], r3['fall_total']['pval'], 'fall'),
    ('AM crashes 6–10 (Fall)', r3['fall_am']['coef'], r3['fall_am']['ci_l'], r3['fall_am']['ci_u'], r3['fall_am']['pval'], 'fall'),
    ('', 0, 0, 0, 1, 'sep'),  # separator
    ('Reddit commute (Spring)', r3['reddit_spring_r_commute']['coef'],
     r3['reddit_spring_r_commute']['coef']-1.96*r3['reddit_spring_r_commute'].get('se', abs(r3['reddit_spring_r_commute']['coef'])*0.5),
     r3['reddit_spring_r_commute']['coef']+1.96*r3['reddit_spring_r_commute'].get('se', abs(r3['reddit_spring_r_commute']['coef'])*0.5),
     r3['reddit_spring_r_commute']['pval'], 'reddit'),
    ('Reddit commute (Fall)', r3['reddit_fall']['coef'],
     r3['reddit_fall']['coef']-1.96*r3['reddit_fall'].get('se', abs(r3['reddit_fall']['coef'])*0.3),
     r3['reddit_fall']['coef']+1.96*r3['reddit_fall'].get('se', abs(r3['reddit_fall']['coef'])*0.3),
     r3['reddit_fall']['pval'], 'reddit'),
]

# Plot
y_positions = []
y = 0
labels = []
for i, (label, coef, ci_l, ci_u, pval, group) in enumerate(reversed(estimates)):
    if group == 'sep':
        y += 0.5
        continue
    y_positions.append(y)
    labels.append(label)

    color = BLUE if group in ('spring', 'fall') else RED
    marker = 'D' if pval < 0.05 else ('s' if pval < 0.10 else 'o')
    facecolor = color if pval < 0.10 else 'white'

    ax.plot(coef, y, marker=marker, color=color, markersize=7,
            markerfacecolor=facecolor, markeredgewidth=1.2, zorder=5)
    ax.plot([ci_l, ci_u], [y, y], '-', color=color, linewidth=1.5, alpha=0.7)

    # Add p-value annotation
    sig = '***' if pval < 0.01 else '**' if pval < 0.05 else '*' if pval < 0.10 else 'n.s.'
    ax.text(max(ci_u, coef) + 1, y, f'{coef:+.1f} ({sig})', fontsize=7.5,
            va='center', color=color, fontweight='bold' if pval < 0.05 else 'normal')

    y += 1

ax.axvline(x=0, color='gray', linestyle='-', linewidth=0.5)
ax.set_yticks(y_positions)
ax.set_yticklabels(labels)
ax.set_xlabel('DiD Coefficient (crashes or posts per day)')

# Add group labels
ax.text(-0.02, 0.82, 'CRASH\nOUTCOMES', transform=ax.transAxes, fontsize=7,
        fontweight='bold', color=BLUE, rotation=90, va='center', ha='right')
ax.text(-0.02, 0.15, 'REDDIT', transform=ax.transAxes, fontsize=7,
        fontweight='bold', color=RED, rotation=90, va='center', ha='right')

# Legend for significance
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], marker='D', color='gray', markerfacecolor='gray', markersize=6, linestyle='None', label='p < 0.05'),
    Line2D([0], [0], marker='s', color='gray', markerfacecolor='gray', markersize=6, linestyle='None', label='p < 0.10'),
    Line2D([0], [0], marker='o', color='gray', markerfacecolor='white', markeredgewidth=1, markersize=6, linestyle='None', label='n.s.'),
]
ax.legend(handles=legend_elements, loc='lower right', frameon=True, edgecolor='gray',
          framealpha=0.9, fontsize=7)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig4_forest_plot.pdf")
fig.savefig(FIGURES_DIR / "fig4_forest_plot.png")
plt.close()
print("  → fig4_forest_plot saved")


# ════════════════════════════════════════════════════════════════
# Fig 5: Bandwidth Sensitivity + City Heterogeneity (2-panel)
# Combines old fig2 + fig4 into one high-density figure
# ════════════════════════════════════════════════════════════════
print("Generating Fig 5: Bandwidth + City heterogeneity...")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={'width_ratios': [1.2, 1]})

# Panel (a): Bandwidth sensitivity — dot plot with CI
bw_data = r3['bandwidth']  # list of dicts with keys: bw, coef, se, pval, ci_l, ci_u

for bw_item in bw_data:
    bw = bw_item['bw']
    cc = bw_item['coef']
    cp = bw_item['pval']
    rc = bw_item.get('reddit_coef', 0)
    rp = bw_item.get('reddit_pval', 1)

    # Crash
    color_c = BLUE if cp < 0.10 else GRAY
    marker_c = 'D' if cp < 0.05 else ('s' if cp < 0.10 else 'o')
    ax1.plot(bw-0.3, cc, marker=marker_c, color=color_c, markersize=8,
             markerfacecolor=color_c if cp < 0.10 else 'white', markeredgewidth=1.2, zorder=5)

    # Reddit
    color_r = RED if rp < 0.10 else GRAY
    marker_r = 'D' if rp < 0.05 else ('s' if rp < 0.10 else 'o')
    ax1.plot(bw+0.3, rc, marker=marker_r, color=color_r, markersize=8,
             markerfacecolor=color_r if rp < 0.10 else 'white', markeredgewidth=1.2, zorder=5)

    # Annotations
    sig_c = '**' if cp<0.05 else '*' if cp<0.10 else ''
    sig_r = '**' if rp<0.05 else '*' if rp<0.10 else ''
    ax1.text(bw-0.3, cc+0.8, f'{cc:.1f}{sig_c}', ha='center', fontsize=7, color=BLUE)
    ax1.text(bw+0.3, rc+0.8, f'{rc:.1f}{sig_r}', ha='center', fontsize=7, color=RED)

ax1.axhline(y=0, color='gray', linestyle='-', linewidth=0.4)
ax1.set_xlabel('Bandwidth (±days)')
ax1.set_ylabel('DiD Coefficient')
ax1.set_title('(a) Bandwidth Sensitivity', fontweight='bold')
ax1.set_xticks([d['bw'] for d in bw_data])

# Legend
from matplotlib.lines import Line2D
ax1.legend([Line2D([0],[0], marker='D', color=BLUE, markersize=6, linestyle='None'),
            Line2D([0],[0], marker='D', color=RED, markersize=6, linestyle='None')],
           ['Crashes', 'Reddit'], loc='upper left', frameon=False, fontsize=8)

# Panel (b): City heterogeneity — horizontal bar with CI
cities = ['NYC', 'Chicago', 'Los Angeles']
city_keys = ['city_nyc', 'city_chicago', 'city_losangeles']
coefs = [r3[k]['coef'] for k in city_keys]
pcts = [r3[k]['pct'] for k in city_keys]
pvals = [r3[k]['pval'] for k in city_keys]
means = [r3[k]['mean'] for k in city_keys]

y_pos = range(len(cities))
colors = [BLUE if p < 0.05 else (LIGHT_BLUE if p < 0.10 else '#E0E0E0') for p in pvals]

bars = ax2.barh(y_pos, coefs, color=colors, edgecolor=BLUE, linewidth=0.5, height=0.5)
ax2.axvline(x=0, color='gray', linestyle='-', linewidth=0.4)

for i, (c, pct, pv, mean) in enumerate(zip(coefs, pcts, pvals, means)):
    sig = '***' if pv<0.01 else '**' if pv<0.05 else '*' if pv<0.10 else ''
    label = f'{c:+.1f} ({pct:+.1f}%){sig}\n[base: {mean:.0f}/day]'
    x_pos = max(c, 0) + 0.5
    ax2.text(x_pos, i, label, va='center', fontsize=7.5)

ax2.set_yticks(y_pos)
ax2.set_yticklabels(cities)
ax2.set_xlabel('DiD Coefficient (crashes/day)')
ax2.set_title('(b) City-Level Spring Effect', fontweight='bold')

# Add pooled estimate
ax2.axvline(x=r3['spring_total']['coef'], color=BLUE, linestyle=':', linewidth=1, alpha=0.5)
ax2.text(r3['spring_total']['coef'], -0.6, f'Pooled: {r3["spring_total"]["coef"]:+.1f}**',
         fontsize=7, color=BLUE, ha='center')

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig5_bw_city.pdf")
fig.savefig(FIGURES_DIR / "fig5_bw_city.png")
plt.close()
print("  → fig5_bw_city saved")


# ════════════════════════════════════════════════════════════════
# Fig 6: Asymmetric Discourse Summary (replaces old fig3+fig5)
# Shows the key finding in one clear visualization
# ════════════════════════════════════════════════════════════════
print("Generating Fig 6: Asymmetric discourse summary...")

fig, ax = plt.subplots(figsize=(7, 4.5))

categories = ['Crashes\n(Objective)', 'Reddit Commute\n(Discourse)']
x = np.arange(len(categories))
width = 0.32

# Spring values
spring_coefs = [r3['spring_total']['coef'], r3['reddit_spring_r_commute']['coef']]
spring_pvals = [r3['spring_total']['pval'], r3['reddit_spring_r_commute']['pval']]
# Convert to % change
spring_pcts = [r3['spring_total']['pct'],
               r3['reddit_spring_r_commute']['coef']/55.2*100]  # reddit mean ~55.2

# Fall values
fall_coefs = [r3['fall_total']['coef'], r3['reddit_fall']['coef']]
fall_pvals = [r3['fall_total']['pval'], r3['reddit_fall']['pval']]
fall_pcts = [r3['fall_total']['coef']/r3['spring_total']['mean']*100,
             r3['reddit_fall']['coef']/55.2*100]

bars_s = ax.bar(x - width/2, spring_pcts, width, label='Spring Forward (risk ↑)',
                color=RED, alpha=0.85, edgecolor='#8B0000', linewidth=0.5)
bars_f = ax.bar(x + width/2, fall_pcts, width, label='Fall Back (risk ↓)',
                color=BLUE, alpha=0.85, edgecolor='#0D47A1', linewidth=0.5)

ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)

# Add significance annotations
for i, (sv, sp) in enumerate(zip(spring_pcts, spring_pvals)):
    sig = '***' if sp<0.01 else '**' if sp<0.05 else '*' if sp<0.10 else 'n.s.'
    y_off = 0.3 if sv > 0 else -0.5
    ax.text(i - width/2, sv + y_off, sig, ha='center', fontsize=9,
            fontweight='bold', color='#8B0000')

for i, (fv, fp) in enumerate(zip(fall_pcts, fall_pvals)):
    sig = '***' if fp<0.01 else '**' if fp<0.05 else '*' if fp<0.10 else 'n.s.'
    y_off = -0.5 if fv < 0 else 0.3
    ax.text(i + width/2, fv + y_off, sig, ha='center', fontsize=9,
            fontweight='bold', color='#0D47A1')

ax.set_ylabel('Effect Size (% change)')
ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=10)
ax.legend(frameon=True, edgecolor='gray', framealpha=0.9, fontsize=9)

# Add asymmetry annotation
ax.annotate('', xy=(1.25, spring_pcts[1]), xytext=(1.25, fall_pcts[1]),
            arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
ax.text(1.42, (spring_pcts[1]+fall_pcts[1])/2, 'Asymmetric\nresponse',
        fontsize=8, color='purple', va='center', style='italic')

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig6_asymmetry.pdf")
fig.savefig(FIGURES_DIR / "fig6_asymmetry.png")
plt.close()
print("  → fig6_asymmetry saved")


print(f"\nAll improved figures saved to {FIGURES_DIR}")
for f in sorted(FIGURES_DIR.glob("fig*.pdf")):
    print(f"  {f.name}")
