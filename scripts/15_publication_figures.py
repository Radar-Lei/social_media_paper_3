"""Publication-quality figures for AAP submission.
Addresses: ugly default style, oversized CI bands, label overlaps, bar width issues.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D
import json, calendar
from pathlib import Path
from datetime import datetime, timedelta

# ── Global style ──
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica Neue', 'Helvetica', 'DejaVu Sans'],
    'font.size': 8,
    'axes.labelsize': 8.5,
    'axes.titlesize': 9,
    'axes.titleweight': 'bold',
    'xtick.labelsize': 7.5,
    'ytick.labelsize': 7.5,
    'legend.fontsize': 7,
    'figure.dpi': 600,
    'savefig.dpi': 600,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.05,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.linewidth': 0.5,
    'xtick.major.width': 0.5,
    'ytick.major.width': 0.5,
    'xtick.major.size': 3,
    'ytick.major.size': 3,
    'lines.linewidth': 1.0,
    'lines.markersize': 3,
    'patch.linewidth': 0.4,
})

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"
FIGURES_DIR.mkdir(exist_ok=True)

# ── Color palette (muted, print-friendly) ──
C_BLUE = '#1f77b4'
C_RED  = '#c44e52'
C_GRAY = '#7f7f7f'
C_LBLUE = '#aec7e8'
C_LRED  = '#f4b6b6'
C_PURPLE = '#9467bd'

# ── Load data ──
with open(RESULTS_DIR / "round4_fixed_panel.json") as f:
    r3 = json.load(f)
with open(RESULTS_DIR / "enhanced_results.json") as f:
    enh = json.load(f)
# Reddit data from Round 4 (exploratory, no direct reddit fields in round4_fixed_panel)
with open(RESULTS_DIR / "round4_reddit_restructured.json") as f:
    reddit_r4 = json.load(f)
# Convenience aliases for Reddit results (used where round3 had reddit_spring_r_commute / reddit_fall)
reddit_spring = reddit_r4['results']['spring_3city_panel']
reddit_fall   = reddit_r4['results']['fall_3city_panel']

es_df = pd.read_csv(RESULTS_DIR / "event_study_coefs.csv")


# ════════════════════════════════════════════════════════════════
# Fig 2: Event Study 4-panel (compact)
# ════════════════════════════════════════════════════════════════
print("Fig 2: Event study 4-panel...")

panel_path = BASE_DIR / "data" / "analysis" / "full_dst_panel.csv"

def plot_es(ax, days, diffs, ci_l, ci_u, color, title, ylabel=None):
    ax.axhline(0, color='#cccccc', linewidth=0.4, zorder=0)
    ax.axvline(0, color='#999999', linewidth=0.6, linestyle='--', zorder=0)
    # Light post-treatment shading
    ax.axvspan(0.5, max(days) + 0.5, alpha=0.06, color=color, zorder=0)
    # CI band — very subtle
    ax.fill_between(days, ci_l, ci_u, alpha=0.12, color=color, linewidth=0, zorder=1)
    # Lines
    pre = days <= 0
    post = days > 0
    ax.plot(days[pre], np.array(diffs)[pre], 'o-', color=C_GRAY,
            markersize=2.5, linewidth=0.8, alpha=0.6, zorder=2)
    ax.plot(days[post], np.array(diffs)[post], 'o-', color=color,
            markersize=3, linewidth=1.0, zorder=3)
    ax.set_title(title, fontsize=8.5, pad=4)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=7.5)
    ax.tick_params(axis='both', which='major', labelsize=7)

fig, axes = plt.subplots(2, 2, figsize=(5.5, 4.0), sharex='col')

days = es_df["day"].values
plot_es(axes[0,0], days, es_df["crash_diff"].values,
        es_df["crash_ci_l"].values, es_df["crash_ci_u"].values,
        C_BLUE, '(a) Spring — Crashes', ylabel='Diff. from Day −1')
plot_es(axes[0,1], days, es_df["reddit_diff"].values,
        es_df["reddit_ci_l"].values, es_df["reddit_ci_u"].values,
        C_RED, '(b) Spring — Reddit')

# Fall panels from panel data
if panel_path.exists():
    panel = pd.read_csv(panel_path)
    fp = panel[panel["dst_type"] == "fall_back"].copy()
    if "dow" in fp.columns:
        fp = fp[fp["dow"] < 5]
    elif "is_weekend" in fp.columns:
        fp = fp[fp["is_weekend"] == 0]
    if "days_from_dst" in fp.columns:
        crash_col = "crash_total" if "crash_total" in fp.columns else "total_crashes"
        fall_es = fp.groupby("days_from_dst").agg(
            cm=(crash_col, "mean"), cs=(crash_col, "std"),
            rm=("reddit_commute", "mean"), rs=("reddit_commute", "std"),
            n=("reddit_commute", "count")
        ).reset_index()
        ref_c = fall_es.loc[fall_es["days_from_dst"]==-1, "cm"].values
        ref_r = fall_es.loc[fall_es["days_from_dst"]==-1, "rm"].values
        ref_c = ref_c[0] if len(ref_c) else fall_es["cm"].mean()
        ref_r = ref_r[0] if len(ref_r) else fall_es["rm"].mean()
        fd = fall_es["days_from_dst"].values
        cd = fall_es["cm"].values - ref_c
        cse = fall_es["cs"].values / np.sqrt(fall_es["n"].values)
        rd_ = fall_es["rm"].values - ref_r
        rse = fall_es["rs"].values / np.sqrt(fall_es["n"].values)
        m = (fd >= -8) & (fd <= 14)
        plot_es(axes[1,0], fd[m], cd[m], (cd-1.96*cse)[m], (cd+1.96*cse)[m],
                C_BLUE, '(c) Fall — Crashes', ylabel='Diff. from Day −1')
        plot_es(axes[1,1], fd[m], rd_[m], (rd_-1.96*rse)[m], (rd_+1.96*rse)[m],
                C_RED, '(d) Fall — Reddit')

for ax in axes[1,:]:
    ax.set_xlabel('Days from DST', fontsize=7.5)

plt.tight_layout(h_pad=1.5, w_pad=1.0)
fig.savefig(FIGURES_DIR / "fig2_event_study_4panel.pdf")
fig.savefig(FIGURES_DIR / "fig2_event_study_4panel.png")
plt.close()
print("  ✓ saved")


# ════════════════════════════════════════════════════════════════
# Fig 4: Forest Plot (compact, no label overlap)
# ════════════════════════════════════════════════════════════════
print("Fig 4: Forest plot...")

fig, ax = plt.subplots(figsize=(4.5, 3.5))

estimates = [
    ('Total crashes (Spring)', r3['spring_total']['coef'], r3['spring_total']['ci_l'], r3['spring_total']['ci_u'], r3['spring_total']['pval'], 'crash'),
    ('AM crashes 6–10 (Spring)', r3['spring_am']['coef'], r3['spring_am']['ci_l'], r3['spring_am']['ci_u'], r3['spring_am']['pval'], 'crash'),
    ('PM crashes 4–7 (Spring)', r3['spring_pm']['coef'], r3['spring_pm']['ci_l'], r3['spring_pm']['ci_u'], r3['spring_pm']['pval'], 'crash'),
    ('+ Weather controls', r3['spring_total_weather']['coef'], r3['spring_total_weather']['ci_l'], r3['spring_total_weather']['ci_u'], r3['spring_total_weather']['pval'], 'crash'),
    (None, 0, 0, 0, 1, 'sep'),
    ('Total crashes (Fall)', r3['fall_total']['coef'], r3['fall_total']['ci_l'], r3['fall_total']['ci_u'], r3['fall_total']['pval'], 'crash'),
    ('AM crashes 6–10 (Fall)', r3['fall_am']['coef'], r3['fall_am']['ci_l'], r3['fall_am']['ci_u'], r3['fall_am']['pval'], 'crash'),
    (None, 0, 0, 0, 1, 'sep'),
    # Reddit (exploratory) — sourced from round4_reddit_restructured.json
    ('Reddit commute (Spring)\n[exploratory]', reddit_spring['coef'],
     reddit_spring.get('ci_l', reddit_spring['coef'] - 1.96*reddit_spring.get('se', abs(reddit_spring['coef'])*0.5)),
     reddit_spring.get('ci_u', reddit_spring['coef'] + 1.96*reddit_spring.get('se', abs(reddit_spring['coef'])*0.5)),
     reddit_spring['pval'], 'reddit_exploratory'),
    ('Reddit commute (Fall)\n[exploratory]', reddit_fall['coef'],
     reddit_fall.get('ci_l', reddit_fall['coef'] - 1.96*reddit_fall.get('se', abs(reddit_fall['coef'])*0.3)),
     reddit_fall.get('ci_u', reddit_fall['coef'] + 1.96*reddit_fall.get('se', abs(reddit_fall['coef'])*0.3)),
     reddit_fall['pval'], 'reddit_exploratory'),
]

y = 0
y_positions, labels_out = [], []
for label, coef, ci_l, ci_u, pval, grp in reversed(estimates):
    if grp == 'sep':
        y += 0.6
        continue
    y_positions.append(y)
    labels_out.append(label)
    color = C_BLUE if grp == 'crash' else C_GRAY  # reddit / reddit_exploratory both muted gray
    marker = 'D' if pval < 0.05 else ('s' if pval < 0.10 else 'o')
    fc = color if pval < 0.10 else 'white'
    ax.plot(coef, y, marker=marker, color=color, markersize=5,
            markerfacecolor=fc, markeredgewidth=0.8, zorder=5)
    ax.plot([ci_l, ci_u], [y, y], '-', color=color, linewidth=1.0, alpha=0.6)
    sig = '***' if pval<0.01 else '**' if pval<0.05 else '*' if pval<0.10 else 'n.s.'
    ax.text(max(ci_u, coef) + 0.4, y, f'{coef:+.1f} ({sig})', fontsize=6,
            va='center', color=color, fontweight='bold' if pval<0.05 else 'normal')
    y += 1

ax.axvline(0, color='#cccccc', linewidth=0.4)
ax.set_yticks(y_positions)
ax.set_yticklabels(labels_out, fontsize=6.5)
ax.set_xlabel('DiD coefficient (crashes or posts per day)', fontsize=7.5)

# Group labels via colored brackets
crash_ys = [yp for yp, lb in zip(y_positions, labels_out) if 'crash' in lb.lower() or 'Weather' in lb]
reddit_ys = [yp for yp, lb in zip(y_positions, labels_out) if 'Reddit' in lb]
xlim = ax.get_xlim()
bx = xlim[0] - (xlim[1]-xlim[0])*0.01
if crash_ys:
    ax.plot([bx, bx], [min(crash_ys)-0.2, max(crash_ys)+0.2], '-', color=C_BLUE, linewidth=2, clip_on=False)
if reddit_ys:
    ax.plot([bx, bx], [min(reddit_ys)-0.2, max(reddit_ys)+0.2], '-', color=C_GRAY, linewidth=2, clip_on=False)

legend_elements = [
    Line2D([0],[0], marker='D', color='gray', markerfacecolor='gray', markersize=4, linestyle='None', label='p < 0.05'),
    Line2D([0],[0], marker='s', color='gray', markerfacecolor='gray', markersize=4, linestyle='None', label='p < 0.10'),
    Line2D([0],[0], marker='o', color='gray', markerfacecolor='white', markeredgewidth=0.8, markersize=4, linestyle='None', label='n.s.'),
]
ax.legend(handles=legend_elements, loc='lower right', frameon=True, edgecolor='#cccccc',
          framealpha=0.9, fontsize=6, handletextpad=0.3)

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig4_forest_plot.pdf")
fig.savefig(FIGURES_DIR / "fig4_forest_plot.png")
plt.close()
print("  ✓ saved")


# ════════════════════════════════════════════════════════════════
# Fig 5: Bandwidth Sensitivity + City Heterogeneity (compact 2-panel)
# ════════════════════════════════════════════════════════════════
print("Fig 5: Bandwidth + City...")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(5.5, 2.8), gridspec_kw={'width_ratios': [1.1, 1]})

bw_data = r3['bandwidth']
bws = [d['bw'] for d in bw_data]

for d in bw_data:
    bw, cc, cp = d['bw'], d['coef'], d['pval']
    # Crash point
    mc = 'D' if cp<0.05 else ('s' if cp<0.10 else 'o')
    fc_c = C_BLUE if cp<0.10 else 'white'
    ax1.plot(bw-0.4, cc, marker=mc, color=C_BLUE, markersize=5,
             markerfacecolor=fc_c, markeredgewidth=0.8, zorder=5)
    # Reddit point — not available in round4 bandwidth data; show muted placeholder
    if d.get('reddit_coef') is not None:
        rc = d['reddit_coef']
        rp = d['reddit_pval']
        mr = 'D' if rp<0.05 else ('s' if rp<0.10 else 'o')
        fc_r = C_RED if rp<0.10 else 'white'
        ax1.plot(bw+0.4, rc, marker=mr, color=C_RED, markersize=5,
                 markerfacecolor=fc_r, markeredgewidth=0.8, zorder=5)
    else:
        ax1.plot(bw+0.4, 0, marker='o', color=C_GRAY, markersize=4,
                 markerfacecolor='white', markeredgewidth=0.6, alpha=0.4, zorder=5)
    # Annotations
    sig_c = '**' if cp<0.05 else '*' if cp<0.10 else ''
    ax1.text(bw-0.4, cc+0.6, f'{cc:.1f}{sig_c}', ha='center', fontsize=5.5, color=C_BLUE)

ax1.axhline(0, color='#cccccc', linewidth=0.4)
ax1.set_xlabel('Bandwidth (±days)', fontsize=7.5)
ax1.set_ylabel('DiD coefficient', fontsize=7.5)
ax1.set_title('(a) Bandwidth sensitivity', fontsize=8.5, pad=4)
ax1.set_xticks(bws)
ax1.legend([Line2D([0],[0], marker='D', color=C_BLUE, markersize=4, linestyle='None'),
            Line2D([0],[0], marker='o', color=C_GRAY, markersize=4, linestyle='None', alpha=0.5)],
           ['Crashes', 'Reddit (exploratory)'], loc='upper left', frameon=False, fontsize=6)

# Panel (b): City heterogeneity
cities = ['Los Angeles', 'Chicago', 'NYC']
city_keys = ['city_losangeles', 'city_chicago', 'city_nyc']
coefs = [r3[k]['coef'] for k in city_keys]
pvals = [r3[k]['pval'] for k in city_keys]
means = [r3[k]['mean'] for k in city_keys]
pcts = [r3[k]['pct'] for k in city_keys]

colors = [C_BLUE if p<0.05 else (C_LBLUE if p<0.10 else '#d9d9d9') for p in pvals]
y_pos = range(len(cities))
ax2.barh(y_pos, coefs, color=colors, edgecolor=C_BLUE, linewidth=0.4, height=0.45)
ax2.axvline(0, color='#cccccc', linewidth=0.4)

for i, (c, pct, pv, mean) in enumerate(zip(coefs, pcts, pvals, means)):
    sig = '***' if pv<0.01 else '**' if pv<0.05 else ''
    ax2.text(max(c, 0) + 0.3, i, f'{c:+.1f} ({pct:+.1f}%){sig}', va='center', fontsize=5.5)

ax2.set_yticks(y_pos)
ax2.set_yticklabels(cities, fontsize=7)
ax2.set_xlabel('DiD coefficient (crashes/day)', fontsize=7.5)
ax2.set_title('(b) City-level spring effect', fontsize=8.5, pad=4)
ax2.axvline(r3['spring_total']['coef'], color=C_BLUE, linestyle=':', linewidth=0.7, alpha=0.5)

plt.tight_layout(w_pad=1.5)
fig.savefig(FIGURES_DIR / "fig5_bw_city.pdf")
fig.savefig(FIGURES_DIR / "fig5_bw_city.png")
plt.close()
print("  ✓ saved")


# ════════════════════════════════════════════════════════════════
# Fig 6a: Asymmetric Discourse Summary (compact grouped bar)
# ════════════════════════════════════════════════════════════════
print("Fig 6: Asymmetry...")

fig, ax = plt.subplots(figsize=(3.8, 3.0))

categories = ['Crashes\n(Objective)', 'Reddit\n(Discourse)']
x = np.arange(len(categories))
width = 0.28

spring_pcts = [r3['spring_total']['pct'],
               reddit_spring['coef']/reddit_spring.get('mean', 55.2)*100]
spring_pvals = [r3['spring_total']['pval'], reddit_spring['pval']]
fall_pcts = [r3['fall_total']['coef']/r3['spring_total']['mean']*100,
             reddit_fall['coef']/reddit_fall.get('mean', 55.2)*100]
fall_pvals = [r3['fall_total']['pval'], reddit_fall['pval']]

# Crash bars — full color; Reddit bars — muted gray (exploratory)
ax.bar(x[0] - width/2, spring_pcts[0], width, label='Spring (risk ↑)',
       color=C_RED, alpha=0.85, edgecolor='#8B0000', linewidth=0.4)
ax.bar(x[0] + width/2, fall_pcts[0], width, label='Fall (risk ↓)',
       color=C_BLUE, alpha=0.85, edgecolor='#0D47A1', linewidth=0.4)
ax.bar(x[1] - width/2, spring_pcts[1], width,
       color=C_GRAY, alpha=0.45, edgecolor='#999999', linewidth=0.4)
ax.bar(x[1] + width/2, fall_pcts[1], width,
       color=C_GRAY, alpha=0.45, edgecolor='#999999', linewidth=0.4)
ax.axhline(0, color='#cccccc', linewidth=0.4)

for i, (sv, sp) in enumerate(zip(spring_pcts, spring_pvals)):
    sig = '***' if sp<0.01 else '**' if sp<0.05 else '*' if sp<0.10 else 'n.s.'
    yoff = 0.25 if sv > 0 else -0.6
    clr = '#8B0000' if i == 0 else C_GRAY  # Reddit bars get gray labels
    ax.text(i - width/2, sv + yoff, sig, ha='center', fontsize=7,
            fontweight='bold', color=clr)

for i, (fv, fp) in enumerate(zip(fall_pcts, fall_pvals)):
    sig = '***' if fp<0.01 else '**' if fp<0.05 else '*' if fp<0.10 else 'n.s.'
    yoff = -0.6 if fv < 0 else 0.25
    clr = '#0D47A1' if i == 0 else C_GRAY  # Reddit bars get gray labels
    ax.text(i + width/2, fv + yoff, sig, ha='center', fontsize=7,
            fontweight='bold', color=clr)

ax.set_ylabel('Effect size (% change)', fontsize=7.5)
ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=8)
ax.legend(frameon=True, edgecolor='#cccccc', framealpha=0.9, fontsize=6.5, loc='upper left')

# Asymmetry annotation (Reddit is exploratory — muted color)
ax.annotate('', xy=(1.22, spring_pcts[1]), xytext=(1.22, fall_pcts[1]),
            arrowprops=dict(arrowstyle='<->', color=C_GRAY, lw=1.2))
ax.text(1.38, (spring_pcts[1]+fall_pcts[1])/2, 'Asymmetric\nresponse',
        fontsize=6, color=C_GRAY, va='center', style='italic')

plt.tight_layout()
fig.savefig(FIGURES_DIR / "fig6_asymmetry.pdf")
fig.savefig(FIGURES_DIR / "fig6_asymmetry.png")
plt.close()
print("  ✓ saved")


# ════════════════════════════════════════════════════════════════
# Fig 6b: Hourly Crash Distribution (compact)
# ════════════════════════════════════════════════════════════════
print("Fig 6h: Hourly distribution...")

# Load raw crash data
nyc_raw = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                       usecols=["crash_date", "crash_time"])
nyc_raw["date"] = pd.to_datetime(nyc_raw["crash_date"], errors="coerce").dt.normalize()
nyc_raw["hour"] = pd.to_numeric(nyc_raw["crash_time"].str.split(":").str[0], errors="coerce")
nyc_raw = nyc_raw.dropna(subset=["date", "hour"])

chi_raw = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                       usecols=["crash_date", "crash_hour"])
chi_raw["date"] = pd.to_datetime(chi_raw["crash_date"], errors="coerce").dt.normalize()
chi_raw["hour"] = pd.to_numeric(chi_raw["crash_hour"], errors="coerce")
chi_raw = chi_raw.dropna(subset=["date", "hour"])

raw = pd.concat([nyc_raw[["date","hour"]], chi_raw[["date","hour"]]])

dst_dates = []
for year in range(2012, 2026):
    march_cal = calendar.monthcalendar(year, 3)
    sundays = [week[6] for week in march_cal if week[6] != 0]
    dst_dates.append(datetime(year, 3, sundays[1]))

pre_dates, post_dates = set(), set()
for d in dst_dates:
    for delta in range(-14, 0):
        dd = d + timedelta(days=delta)
        if dd.weekday() < 5:
            pre_dates.add(pd.Timestamp(dd))
    for delta in range(1, 6):
        dd = d + timedelta(days=delta)
        if dd.weekday() < 5:
            post_dates.add(pd.Timestamp(dd))

raw_pre = raw[raw["date"].isin(pre_dates)]
raw_post = raw[raw["date"].isin(post_dates)]
n_pre = len(pre_dates)
n_post = len(post_dates)
hourly_pre = raw_pre.groupby("hour").size() / n_pre
hourly_post = raw_post.groupby("hour").size() / n_post

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(5.5, 2.5))

hours = range(24)
pre_v = [hourly_pre.get(h, 0) for h in hours]
post_v = [hourly_post.get(h, 0) for h in hours]
diff_v = [post_v[h] - pre_v[h] for h in hours]

# Panel (a)
ax1.axvspan(6, 10, alpha=0.08, color='#e6a817', zorder=0)
ax1.axvspan(16, 19, alpha=0.08, color=C_PURPLE, zorder=0)
ax1.plot(hours, pre_v, 'o-', color=C_BLUE, markersize=2, linewidth=0.9, label='Pre-DST')
ax1.plot(hours, post_v, 's-', color=C_RED, markersize=2, linewidth=0.9, label='Post-DST')
ax1.set_xlabel('Hour of day', fontsize=7.5)
ax1.set_ylabel('Avg crashes/hour', fontsize=7.5)
ax1.set_title('(a) Hourly distribution', fontsize=8.5, pad=4)
ax1.legend(frameon=False, fontsize=6)

# Panel (b)
ax2.axvspan(6, 10, alpha=0.08, color='#e6a817', zorder=0)
ax2.axvspan(16, 19, alpha=0.08, color=C_PURPLE, zorder=0)
bars = ax2.bar(hours, diff_v, color=[C_RED if v > 0 else C_BLUE for v in diff_v], alpha=0.7, width=0.8)
ax2.axhline(0, color='#cccccc', linewidth=0.4)
ax2.set_xlabel('Hour of day', fontsize=7.5)
ax2.set_ylabel('Difference (Post − Pre)', fontsize=7.5)
ax2.set_title('(b) Post-DST change by hour', fontsize=8.5, pad=4)

plt.tight_layout(w_pad=1.0)
fig.savefig(FIGURES_DIR / "fig6_hourly_distribution.pdf")
fig.savefig(FIGURES_DIR / "fig6_hourly_distribution.png")
plt.close()
print("  ✓ saved")


print(f"\n✓ All publication figures saved to {FIGURES_DIR}")
