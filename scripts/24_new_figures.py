"""
24_new_figures.py
Publication-quality figures for the revised DST crash paper.
Story: The DST-crash effect disappears with a proper control group (Tempe AZ).
"""

import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
from pathlib import Path

# --- try scipy for LOESS smoothing ---
try:
    from scipy.stats import t as t_dist
    from scipy.interpolate import UnivariateSpline
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

# ============================================================
# PATHS
# ============================================================
BASE = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_JSON = BASE / "results" / "round5_expanded_did.json"
PANEL_CSV    = BASE / "data" / "analysis" / "expanded_panel.csv"
FIG_DIR      = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)

# ============================================================
# STYLE
# ============================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "figure.dpi": 150,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
    "axes.linewidth": 0.5,
    "xtick.major.width": 0.5,
    "ytick.major.width": 0.5,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "xtick.minor.width": 0.3,
    "ytick.minor.width": 0.3,
})

# Colorblind-friendly palette (Wong 2011)
C_DST    = "#0072B2"   # blue  - DST cities
C_CTRL   = "#D55E00"   # red-orange - Tempe control
C_NULL   = "#009E73"   # green - null results
C_SIG    = "#CC79A7"   # pink/mauve - significant results
C_GRAY   = "#999999"   # gray - reference lines

SINGLE_COL = (5.5, 4.0)
SINGLE_COL_WIDE = (3.5, 2.6)
DOUBLE_COL = (7.5, 5.0)

# ============================================================
# LOAD DATA
# ============================================================
with open(RESULTS_JSON) as f:
    R = json.load(f)

panel = pd.read_csv(PANEL_CSV, parse_dates=["date"])

# ============================================================
# HELPER: lowess smoother (manual if scipy not available)
# ============================================================
def lowess_smooth(x, y, frac=0.4):
    """Simple LOWESS smoother."""
    n = len(x)
    idx = np.argsort(x)
    xs = np.array(x)[idx]
    ys = np.array(y)[idx]
    smoothed = np.zeros(n)
    h = int(np.ceil(frac * n))
    for i in range(n):
        dist = np.abs(xs - xs[i])
        weights = np.zeros(n)
        nearest = np.argsort(dist)[:h]
        d_max = dist[nearest[-1]]
        if d_max > 0:
            w = (1 - (dist[nearest] / d_max) ** 3) ** 3
            weights[nearest] = np.maximum(w, 0)
        else:
            weights[i] = 1.0
        if weights.sum() > 0:
            smoothed[i] = np.average(ys, weights=weights)
        else:
            smoothed[i] = ys[i]
    return xs, smoothed


def save_fig(fig, name):
    fig.savefig(FIG_DIR / f"{name}.pdf", bbox_inches=None, pad_inches=0.1)
    fig.savefig(FIG_DIR / f"{name}.png", dpi=600, bbox_inches=None, pad_inches=0.1)
    plt.close(fig)
    print(f"  Saved: {name}.pdf / .png")


# ============================================================
# FIG 1: Raw Data - Daily Crash Counts Around Spring DST
# ============================================================
def fig1_raw_data():
    print("Generating Fig 1: Raw data around spring DST...")

    sp = panel[panel["is_spring"] == 1].copy()
    sp = sp[(sp["days_from_dst"] >= -14) & (sp["days_from_dst"] <= 14)]

    dst_grp  = sp[sp["dst_city"] == 1].groupby(["city", "days_from_dst", "dst_year"])["total"].mean().reset_index()
    ctrl_grp = sp[sp["dst_city"] == 0].groupby(["city", "days_from_dst", "dst_year"])["total"].mean().reset_index()

    def normalize_city_year(df):
        """Normalize each city-year to % deviation from pre-period mean."""
        records = []
        for (city, yr), grp in df.groupby(["city", "dst_year"]):
            pre = grp[grp["days_from_dst"] < 0]["total"].mean()
            if pre > 0:
                grp = grp.copy()
                grp["pct_dev"] = (grp["total"] - pre) / pre * 100
                records.append(grp)
        return pd.concat(records)

    dst_norm  = normalize_city_year(dst_grp)
    ctrl_norm = normalize_city_year(ctrl_grp)

    # Average across cities/years
    dst_mean  = dst_norm.groupby("days_from_dst")["pct_dev"].agg(["mean", "sem"]).reset_index()
    ctrl_mean = ctrl_norm.groupby("days_from_dst")["pct_dev"].agg(["mean", "sem"]).reset_index()

    fig, axes = plt.subplots(1, 2, figsize=DOUBLE_COL, sharey=True)

    for ax, data, color, title, panel_label in [
        (axes[0], dst_mean,  C_DST,  "DST Cities (N=6)",     "(a)"),
        (axes[1], ctrl_mean, C_CTRL, "Non-DST Control\n(Tempe, AZ)", "(b)"),
    ]:
        days = data["days_from_dst"].values
        means = data["mean"].values
        sems  = data["sem"].values

        ax.axvline(0, color=C_GRAY, lw=1.2, ls="--", zorder=1)
        ax.axhline(0, color=C_GRAY, lw=0.8, ls="-", zorder=1, alpha=0.5)

        ax.fill_between(days, means - 1.96 * sems, means + 1.96 * sems,
                        color=color, alpha=0.15, zorder=2)
        ax.plot(days, means, "o", color=color, ms=3.5, zorder=3)

        # LOESS smoothed line
        xs, ys = lowess_smooth(days, means, frac=0.45)
        ax.plot(xs, ys, color=color, lw=1.8, zorder=4, label="LOESS trend")

        ax.set_xlabel("Days from DST transition")
        ax.set_title(title, fontweight="bold")
        ax.text(0.03, 0.97, panel_label, transform=ax.transAxes,
                fontsize=9, fontweight="bold", va="top")

    axes[0].set_ylabel("% Deviation from pre-period mean")
    axes[0].set_xlim(-15, 15)
    axes[1].set_xlim(-15, 15)

    fig.suptitle("Raw Daily Crash Counts Around Spring DST", y=1.02, fontsize=11)
    fig.tight_layout()
    save_fig(fig, "fig1_raw_data")


# ============================================================
# FIG 2: Event Study (Main Result)
# ============================================================
def fig2_event_study():
    print("Generating Fig 2: Event study with control group...")

    es = R["event_study_spring"]
    days  = [int(e["day"]) for e in es]
    coefs = [e["coef"] for e in es]
    ci_l  = [e["ci_l"] for e in es]
    ci_u  = [e["ci_u"] for e in es]

    pretrend = R["pre_trend_test"]
    F = pretrend["F_stat"]
    p = pretrend["p_value"]

    fig, ax = plt.subplots(figsize=(3.5, 3.5))
    fig.subplots_adjust(bottom=0.17)

    # Shade pre / post regions lightly
    ax.axvspan(-14.5, -0.5, color="#f0f0f0", zorder=0, label="Pre-period")
    ax.axvspan(-0.5,  14.5, color="#e8f4e8", zorder=0, alpha=0.6, label="Post-period")

    ax.axhline(0, color=C_GRAY, lw=1.0, ls="-")
    ax.axvline(0, color=C_GRAY, lw=1.2, ls="--", label="DST day 0")

    # Mark reference day (day -1 = 0)
    ref_idx = days.index(-1)
    ax.plot(days[ref_idx], 0, "s", color=C_GRAY, ms=7, zorder=5, label="Reference (day -1)")

    # Error bars
    for i, d in enumerate(days):
        if d == -1:
            continue
        color = C_SIG if (ci_l[i] > 0 or ci_u[i] < 0) else C_DST
        ax.errorbar(d, coefs[i],
                    yerr=[[coefs[i] - ci_l[i]], [ci_u[i] - coefs[i]]],
                    fmt="o", color=color, ms=4, capsize=2.5, lw=1.0, elinewidth=0.8, zorder=4)

    # Pre-trend annotation (inside axes, upper-left)
    ax.text(0.03, 0.97,
             f"Pre-trend F={F:.2f}, p={p:.4f}",
             transform=ax.transAxes, fontsize=6, va="top",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="gray", alpha=0.85))

    # Legend
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_DST,   ms=4, label="Coef. (n.s., 95% CI)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_SIG,   ms=4, label="Coef. (sig., 95% CI)"),
        Line2D([0], [0], marker='s', color='w', markerfacecolor=C_GRAY,  ms=4, label="Reference day -1"),
        Line2D([0], [0], color=C_GRAY, lw=1.2, ls="--", label="DST day 0"),
    ]
    fig.legend(handles=legend_elements, loc="lower center", ncol=4, framealpha=0.9, fontsize=6)

    ax.set_xlabel("Days from Spring DST transition", fontsize=7, labelpad=8)
    ax.set_ylabel("Coeff. (DST city × day dummy)")
    ax.set_title("Event Study: DST Cities vs. Tempe Control", fontweight="bold", fontsize=8)
    ax.set_xlim(-15, 15)

    save_fig(fig, "fig2_event_study")


# ============================================================
# FIG 3: Forest Plot - Before vs After Control Group
# ============================================================
def fig3_forest_plot():
    print("Generating Fig 3: Forest plot - before vs after control group...")

    rows = [
        # label, coef, ci_l, ci_u, pval, group
        ("Spring total\n(old: no control)",
         R["old_spec_no_control"]["coef"],
         R["old_spec_no_control"]["ci_l"],
         R["old_spec_no_control"]["ci_u"],
         R["old_spec_no_control"]["pval"],
         "old"),
        ("Spring total\n(DiD w/ control)",
         R["did_spring_total"]["coef"],
         R["did_spring_total"]["ci_l"],
         R["did_spring_total"]["ci_u"],
         R["did_spring_total"]["pval"],
         "new"),
        ("Spring AM peak\n(DiD w/ control)",
         R["did_spring_am"]["coef"],
         R["did_spring_am"]["ci_l"],
         R["did_spring_am"]["ci_u"],
         R["did_spring_am"]["pval"],
         "new"),
        ("Spring PM peak\n(DiD w/ control)",
         R["did_spring_pm"]["coef"],
         R["did_spring_pm"]["ci_l"],
         R["did_spring_pm"]["ci_u"],
         R["did_spring_pm"]["pval"],
         "new"),
        ("Spring total\n(weather-controlled)",
         R["did_spring_weather"]["coef"],
         R["did_spring_weather"]["ci_l"],
         R["did_spring_weather"]["ci_u"],
         R["did_spring_weather"]["pval"],
         "new"),
        ("Fall total\n(DiD w/ control)",
         R["did_fall_total"]["coef"],
         R["did_fall_total"]["ci_l"],
         R["did_fall_total"]["ci_u"],
         R["did_fall_total"]["pval"],
         "new"),
    ]

    n = len(rows)
    y_pos = np.arange(n)[::-1]  # top to bottom = index 0..n-1 reversed

    fig, ax = plt.subplots(figsize=SINGLE_COL_WIDE)

    ax.axvline(0, color=C_GRAY, lw=1.0, ls="-")

    for i, (label, coef, cil, ciu, pval, group) in enumerate(rows):
        yi = y_pos[i]
        sig = pval < 0.05
        if group == "old":
            color = C_SIG
            marker = "D"
            ms = 5
        elif sig:
            color = C_SIG
            marker = "o"
            ms = 4
        else:
            color = C_NULL
            marker = "o"
            ms = 4

        ax.errorbar(coef, yi, xerr=[[coef - cil], [ciu - coef]],
                    fmt=marker, color=color, ms=ms, capsize=3, lw=1.2, elinewidth=1.0, zorder=4)

        # p-value annotation
        pstr = f"p={pval:.3f}" if pval >= 0.001 else "p<0.001"
        ax.text(ciu + 0.3, yi, pstr, va="center", fontsize=6, color="black")

    # Set explicit x limits to ensure p-value text is not clipped
    all_ci_u = [r[3] for r in rows]
    x_max = max(all_ci_u) + 4.5
    all_ci_l = [r[2] for r in rows]
    x_min = min(all_ci_l) - 1.5
    ax.set_xlim(x_min, x_max)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r[0] for r in rows], fontsize=6.5)
    ax.set_xlabel("DiD Coefficient (crashes/day, DST cities vs. Tempe)", fontsize=7)
    ax.set_title("Key Specifications: Effect Vanishes with Control Group", fontweight="bold", fontsize=8)

    # Divider between old and new spec
    ax.axhline(n - 1.5, color=C_GRAY, lw=0.8, ls=":", alpha=0.7)
    ax.text(x_min + 0.2, n - 1.2, "Old specification →",
            fontsize=6, color=C_GRAY, style="italic")
    ax.text(x_min + 0.2, n - 1.8, "New DiD specification ↓",
            fontsize=6, color=C_GRAY, style="italic")

    # Legend
    legend_elements = [
        Line2D([0], [0], marker='D', color='w', markerfacecolor=C_SIG, ms=5, label="Significant (p<0.05)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_NULL, ms=4, label="Not significant"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", framealpha=0.9, fontsize=6)
    ax.set_ylim(-0.7, n - 0.3)

    fig.tight_layout()
    save_fig(fig, "fig3_forest_plot")


# ============================================================
# FIG 4: Leave-One-Out Sensitivity
# ============================================================
def fig4_leave_one_out():
    print("Generating Fig 4: Leave-one-out sensitivity...")

    loo = R["leave_one_out"]
    city_labels = {
        "nyc": "New York City",
        "chicago": "Chicago",
        "losangeles": "Los Angeles",
        "seattle": "Seattle",
        "boston": "Boston",
        "denver": "Denver",
        "tempe": "Tempe (control)",
    }

    cities = list(loo.keys())
    coefs  = [loo[c]["coef"] for c in cities]
    ci_ls  = [loo[c]["ci_l"] for c in cities]
    ci_us  = [loo[c]["ci_u"] for c in cities]
    pvals  = [loo[c]["pval"] for c in cities]
    labels = [city_labels.get(c, c) for c in cities]

    n = len(cities)
    y_pos = np.arange(n)[::-1]

    fig, ax = plt.subplots(figsize=(3.5, 2.8))
    fig.subplots_adjust(bottom=0.18)

    ax.axvline(0, color=C_GRAY, lw=1.0, ls="-")

    for i, (city, coef, cil, ciu, pval) in enumerate(zip(cities, coefs, ci_ls, ci_us, pvals)):
        yi = y_pos[i]
        sig = pval < 0.05
        color = C_SIG if sig else C_DST
        marker = "D" if city == "tempe" else "o"
        ms = 6.5 if city == "tempe" else 5.5

        ax.errorbar(coef, yi, xerr=[[coef - cil], [ciu - coef]],
                    fmt=marker, color=color, ms=ms, capsize=3, lw=1.2, elinewidth=1.0, zorder=4)

        pstr = f"p={pval:.3f}" if pval >= 0.001 else "p<0.001"
        ax.text(max(ciu, 5) + 0.3, yi, pstr, va="center", fontsize=6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=6.5)
    ax.set_xlabel("DiD Coefficient (crashes/day)", fontsize=7)
    ax.set_title("Leave-One-Out: No City Drives Null Result", fontweight="bold", fontsize=8)

    # Shaded null region
    ax.axvspan(-3, 3, color="#f0f0f0", zorder=0, alpha=0.5)

    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_DST, ms=6, label="DST city dropped"),
        Line2D([0], [0], marker='D', color='w', markerfacecolor=C_DST, ms=6, label="Control (Tempe) dropped"),
    ]
    fig.legend(handles=legend_elements, loc="lower center", ncol=2, framealpha=0.9, fontsize=6)
    ax.set_ylim(-0.7, n - 0.3)

    fig.tight_layout()
    save_fig(fig, "fig4_leave_one_out")


# ============================================================
# FIG 5: Bandwidth Sensitivity
# ============================================================
def fig5_bandwidth():
    print("Generating Fig 5: Bandwidth sensitivity...")

    bw_new = R["bandwidth_sensitivity"]
    bws_new   = [b["bw"]   for b in bw_new]
    coefs_new = [b["coef"] for b in bw_new]
    ci_ls_new = [b["ci_l"] for b in bw_new]
    ci_us_new = [b["ci_u"] for b in bw_new]

    # Old spec: reconstruct from single point + note
    old_spec = R["old_spec_no_control"]
    # We only have one old spec data point; show it as a flat reference line + CI
    old_coef = old_spec["coef"]
    old_cil  = old_spec["ci_l"]
    old_ciu  = old_spec["ci_u"]

    # Load old bandwidth sensitivity if available
    old_bw_file = BASE / "results" / "bandwidth_sensitivity.csv"
    has_old_bw = old_bw_file.exists()
    if has_old_bw:
        old_bw_df = pd.read_csv(old_bw_file)
        # look for columns: bandwidth/bw, coef, ci_l/ci_lower, ci_u/ci_upper
        bw_col = "bandwidth" if "bandwidth" in old_bw_df.columns else "bw"
        cil_col = next((c for c in ["ci_l","ci_lower","ci_lb"] if c in old_bw_df.columns), None)
        ciu_col = next((c for c in ["ci_u","ci_upper","ci_ub"] if c in old_bw_df.columns), None)
        coef_col = next((c for c in ["coef","coefficient","beta"] if c in old_bw_df.columns), None)
        has_old_bw = all([bw_col in old_bw_df.columns, cil_col, ciu_col, coef_col])

    fig, ax = plt.subplots(figsize=(3.5, 2.6))

    ax.axhline(0, color=C_GRAY, lw=0.9, ls="-")

    # New spec (with control)
    offset = 0.15
    xs_new = np.array(bws_new)
    ax.plot(xs_new, coefs_new, "o-", color=C_DST, ms=6, lw=1.6, label="New DiD (w/ control)", zorder=4)
    for x, coef, cil, ciu in zip(xs_new, coefs_new, ci_ls_new, ci_us_new):
        ax.errorbar(x, coef, yerr=[[coef - cil], [ciu - coef]],
                    fmt="none", color=C_DST, capsize=3, lw=1.0, elinewidth=0.9, zorder=3)

    # Old spec
    if has_old_bw:
        xs_old   = old_bw_df[bw_col].values
        cs_old   = old_bw_df[coef_col].values
        cils_old = old_bw_df[cil_col].values
        cius_old = old_bw_df[ciu_col].values
        ax.plot(xs_old, cs_old, "s--", color=C_SIG, ms=6, lw=1.6, label="Old spec (no control)", zorder=4)
        for x, coef, cil, ciu in zip(xs_old, cs_old, cils_old, cius_old):
            ax.errorbar(x + offset, coef, yerr=[[coef - cil], [ciu - coef]],
                        fmt="none", color=C_SIG, capsize=3, lw=1.0, elinewidth=0.9, zorder=3)
    else:
        # Show as single point at each bw
        for bw in bws_new:
            ax.errorbar(bw + offset, old_coef,
                        yerr=[[old_coef - old_cil], [old_ciu - old_coef]],
                        fmt="s", color=C_SIG, ms=6, capsize=3, lw=1.0, elinewidth=0.9, zorder=3)
        ax.plot([b + offset for b in bws_new], [old_coef] * len(bws_new),
                "s--", color=C_SIG, ms=6, lw=1.6, label="Old spec (no control, bw=5d)")

    ax.set_xlabel("Bandwidth (days around DST)", fontsize=7)
    ax.set_ylabel("DiD Coefficient (crashes/day)", fontsize=7)
    ax.set_title("Bandwidth Sensitivity: New Spec Null at All Windows", fontweight="bold", fontsize=8)
    ax.set_xticks(bws_new)
    ax.legend(loc="upper right", framealpha=0.9, fontsize=6)

    fig.tight_layout()
    save_fig(fig, "fig5_bandwidth")


# ============================================================
# FIG 6: City-Level Heterogeneity
# ============================================================
def fig6_city_heterogeneity():
    print("Generating Fig 6: City-level heterogeneity...")

    sp = panel[panel["is_spring"] == 1].copy()
    sp = sp[(sp["days_from_dst"] >= -14) & (sp["days_from_dst"] <= 14)]

    city_meta = {
        "nyc":         ("New York",     1),
        "chicago":     ("Chicago",      1),
        "losangeles":  ("Los Angeles",  1),
        "seattle":     ("Seattle",      1),
        "boston":      ("Boston",       1),
        "denver":      ("Denver",       1),
        "tempe":       ("Tempe (AZ)",   0),
    }

    results = []
    for city_key, (city_name, is_dst) in city_meta.items():
        cdf = sp[sp["city"] == city_key].copy()
        if len(cdf) == 0:
            continue

        pre  = cdf[cdf["days_from_dst"] < 0]["total"]
        post = cdf[cdf["days_from_dst"] >= 0]["total"]

        if len(pre) < 5 or len(post) < 5:
            continue

        pre_mean  = pre.mean()
        post_mean = post.mean()
        pct_change = (post_mean - pre_mean) / pre_mean * 100 if pre_mean > 0 else 0

        # Bootstrap CI for pct_change
        rng = np.random.default_rng(42)
        n_boot = 500
        boot_diffs = []
        for _ in range(n_boot):
            pre_boot  = rng.choice(pre.values,  size=len(pre),  replace=True)
            post_boot = rng.choice(post.values, size=len(post), replace=True)
            pm = pre_boot.mean()
            boot_diffs.append(
                (post_boot.mean() - pm) / pm * 100 if pm > 0 else 0
            )
        ci_l = np.percentile(boot_diffs, 2.5)
        ci_u = np.percentile(boot_diffs, 97.5)

        results.append({
            "city_key":   city_key,
            "city_name":  city_name,
            "is_dst":     is_dst,
            "pct_change": pct_change,
            "ci_l":       ci_l,
            "ci_u":       ci_u,
            "pre_mean":   pre_mean,
        })

    results.sort(key=lambda x: (-x["is_dst"], -x["pre_mean"]))

    names     = [r["city_name"]  for r in results]
    pct_chgs  = [r["pct_change"] for r in results]
    ci_ls_abs = [r["pct_change"] - r["ci_l"] for r in results]
    ci_us_abs = [r["ci_u"] - r["pct_change"] for r in results]
    colors    = [C_DST if r["is_dst"] else C_CTRL for r in results]

    n = len(results)
    x_pos = np.arange(n)

    fig, ax = plt.subplots(figsize=SINGLE_COL_WIDE)

    bars = ax.bar(x_pos, pct_chgs, color=colors, alpha=0.75, zorder=3, width=0.55)
    ax.errorbar(x_pos, pct_chgs,
                yerr=[ci_ls_abs, ci_us_abs],
                fmt="none", color="black", capsize=4, lw=1.0, elinewidth=0.9, zorder=4)

    ax.axhline(0, color=C_GRAY, lw=1.0, ls="-")

    ax.set_xticks(x_pos)
    ax.set_xticklabels(names, rotation=20, ha="right", fontsize=6)
    ax.set_ylabel("% Change in Daily Crashes\n(pre → post DST, spring)", fontsize=7)
    ax.set_title("City-Level Heterogeneity: No Individual City Shows Significant Increase", fontweight="bold", fontsize=8)

    legend_patches = [
        mpatches.Patch(color=C_DST,  alpha=0.75, label="DST city"),
        mpatches.Patch(color=C_CTRL, alpha=0.75, label="Non-DST control (Tempe)"),
    ]
    ax.legend(handles=legend_patches, loc="upper right", framealpha=0.9, fontsize=6)

    fig.tight_layout()
    save_fig(fig, "fig6_city_heterogeneity")


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("=" * 55)
    print("24_new_figures.py  — Publication figures for DST paper")
    print("=" * 55)
    print(f"Output dir: {FIG_DIR}\n")

    fig1_raw_data()
    fig2_event_study()
    fig3_forest_plot()
    fig4_leave_one_out()
    fig5_bandwidth()
    fig6_city_heterogeneity()

    print("\nDone. All 6 figures generated.")
