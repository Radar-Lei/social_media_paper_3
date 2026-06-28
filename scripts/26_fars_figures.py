"""
26_fars_figures.py
Publication-quality figures for FARS (national fatal crash) results.
Fig 7: FARS event study (spring, total fatal crashes)
Fig 8: FARS comparison - with vs without control
"""

import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pathlib import Path

# ============================================================
# PATHS
# ============================================================
BASE = Path("/Users/leida/Cline/social_media_paper_3")
FARS_JSON = BASE / "results" / "round5_fars.json"
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)

# ============================================================
# STYLE (matches 24_new_figures.py)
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

C_DST    = "#0072B2"   # blue
C_CTRL   = "#D55E00"   # red-orange
C_NULL   = "#009E73"   # green
C_SIG    = "#CC79A7"   # pink/mauve
C_GRAY   = "#999999"   # gray

DOUBLE_COL = (7.5, 5.0)
SINGLE_COL_WIDE = (3.5, 2.6)


def save_fig(fig, name):
    fig.savefig(FIG_DIR / f"{name}.pdf", bbox_inches=None, pad_inches=0.1)
    fig.savefig(FIG_DIR / f"{name}.png", dpi=600, bbox_inches=None, pad_inches=0.1)
    plt.close(fig)
    print(f"  Saved: {name}.pdf / .png")


# ============================================================
# LOAD DATA
# ============================================================
with open(FARS_JSON) as f:
    R = json.load(f)


# ============================================================
# FIG 7: FARS Event Study (Spring, Total Fatal Crashes)
# ============================================================
def fig7_fars_event_study():
    print("Generating Fig 7: FARS event study...")

    es = R["event_study"]
    days  = [e["delta"] for e in es]
    coefs = [e["coef"]  for e in es]
    ci_l  = [e["ci_low"]  for e in es]
    ci_u  = [e["ci_high"] for e in es]

    pre_f = R["pre_trend_test"]["f_stat"]
    pre_p = R["pre_trend_test"]["f_pval"]

    fig, ax = plt.subplots(figsize=(3.5, 3.2))
    fig.subplots_adjust(bottom=0.15)

    # Shade pre/post regions
    ax.axvspan(-14.5, -0.5, color="#f0f0f0", zorder=0)
    ax.axvspan(-0.5,  14.5, color="#e8f4e8", zorder=0, alpha=0.6)

    ax.axhline(0, color=C_GRAY, lw=1.0, ls="-")
    ax.axvline(0, color=C_GRAY, lw=1.2, ls="--")

    # Reference day (-1)
    ref_idx = days.index(-1)
    ax.plot(days[ref_idx], 0, "s", color=C_GRAY, ms=8, zorder=5)

    # Error bars for each day
    for i, d in enumerate(days):
        if d == -1:
            continue
        sig = (ci_l[i] > 0 or ci_u[i] < 0)
        color = C_SIG if sig else C_DST
        ax.errorbar(d, coefs[i],
                    yerr=[[coefs[i] - ci_l[i]], [ci_u[i] - coefs[i]]],
                    fmt="o", color=color, ms=4, capsize=2.5,
                    lw=1.0, elinewidth=0.8, zorder=4)

    # Pre-trend annotation (upper-left inside axes)
    ax.text(0.03, 0.97,
             f"Pre-trend F = {pre_f:.2f}, p = {pre_p:.3f}",
             transform=ax.transAxes, fontsize=6, va="top",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                       edgecolor="gray", alpha=0.85))

    # Legend (bottom center, below pre-trend annotation)
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_DST,
               ms=4, label="Coef. (n.s., 95% CI)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_SIG,
               ms=4, label="Coef. (sig., 95% CI)"),
        Line2D([0], [0], marker='s', color='w', markerfacecolor=C_GRAY,
               ms=5, label="Reference (day $-$1)"),
        Line2D([0], [0], color=C_GRAY, lw=1.2, ls="--", label="DST day 0"),
    ]
    fig.legend(handles=legend_elements, loc="lower center",
               ncol=4, framealpha=0.9, fontsize=6,
               bbox_to_anchor=(0.5, 0.0))

    ax.set_xlabel("Days from Spring DST Transition", fontsize=7, labelpad=8)
    ax.set_ylabel("Coefficient (day $\\times$ DST-state interaction)", fontsize=7)
    ax.set_title("FARS Event Study: Spring DST and Total Fatal Crashes\n"
                 "(51 states, 2012\u20132022, AZ+HI as control)",
                 fontweight="bold", fontsize=8)
    ax.set_xlim(-15, 15)
    save_fig(fig, "fig7_fars_event_study")


# ============================================================
# FIG 8: FARS Comparison - With vs Without Control
# ============================================================
def fig8_fars_comparison():
    print("Generating Fig 8: FARS comparison forest plot...")

    comp = R["no_control_comparison"]

    # Define rows: (label pair, key, with_p_label, without_p_label)
    outcomes = [
        ("Spring total",  "spring_total"),
        ("Spring AM (6\u201310)", "spring_am"),
        ("Spring PM (16\u201319)", "spring_pm"),
        ("Fall total",    "fall_total"),
    ]

    # Build row data: for each outcome, two rows (with control, without control)
    rows = []
    for label, key in outcomes:
        wc = comp[key]["with_control"]
        nc = comp[key]["without_control"]
        # With control
        rows.append({
            "label": f"{label}: DiD (with AZ/HI control)",
            "coef": wc["coef"],
            "se": wc["se"],
            "p": wc["p"],
            "pct": wc["pct_effect"],
            "group": "with",
            "outcome": label,
        })
        # Without control
        rows.append({
            "label": f"{label}: Pre-post (DST states only)",
            "coef": nc["coef"],
            "se": nc["se"],
            "p": nc["p"],
            "pct": nc["pct_effect"],
            "group": "without",
            "outcome": label,
        })

    n = len(rows)
    y_pos = np.arange(n)[::-1]

    fig, ax = plt.subplots(figsize=(3.5, 4.0))
    fig.subplots_adjust(bottom=0.18)

    ax.axvline(0, color=C_GRAY, lw=1.0, ls="-")

    for i, row in enumerate(rows):
        yi = y_pos[i]
        coef = row["coef"]
        se = row["se"]
        ci_l = coef - 1.96 * se
        ci_u = coef + 1.96 * se
        p = row["p"]

        sig = p < 0.05
        if row["group"] == "with":
            color = C_SIG if sig else C_NULL
            marker = "o"
        else:
            color = C_SIG if sig else C_DST
            marker = "D"

        ms = 6
        ax.errorbar(coef, yi, xerr=[[coef - ci_l], [ci_u - coef]],
                    fmt=marker, color=color, ms=ms, capsize=3,
                    lw=1.2, elinewidth=1.0, zorder=4)

        # p-value annotation
        if p < 0.001:
            pstr = "p<0.001***"
        elif p < 0.01:
            pstr = f"p={p:.3f}**"
        elif p < 0.05:
            pstr = f"p={p:.3f}*"
        else:
            pstr = f"p={p:.3f}"

        # Also show pct effect
        pct_str = f"{row['pct']:+.1f}%"
        ax.text(ci_u + 0.005, yi, f"  {pct_str}, {pstr}",
                va="center", fontsize=5.5, color="black")

    # Dividers between outcome groups
    for j in range(1, len(outcomes)):
        div_y = y_pos[j * 2 - 1] - 0.5
        ax.axhline(div_y, color=C_GRAY, lw=0.5, ls=":", alpha=0.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r["label"] for r in rows], fontsize=6)
    ax.set_xlabel("DiD Coefficient (fatal crashes per state-day)", fontsize=7, labelpad=8)
    ax.set_title("FARS: Effect of DST With vs. Without Non-DST Control States",
                 fontweight="bold", fontsize=8)

    # Legend
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_NULL,
               ms=4, label="DiD with control (n.s.)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_SIG,
               ms=4, label="DiD with control (sig.)"),
        Line2D([0], [0], marker='D', color='w', markerfacecolor=C_DST,
               ms=4, label="Pre-post no control (n.s.)"),
        Line2D([0], [0], marker='D', color='w', markerfacecolor=C_SIG,
               ms=4, label="Pre-post no control (sig.)"),
    ]
    fig.legend(handles=legend_elements, loc="lower center",
              ncol=4, framealpha=0.9, fontsize=6)

    ax.set_ylim(-0.7, n - 0.3)

    save_fig(fig, "fig8_fars_comparison")


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("=" * 55)
    print("26_fars_figures.py  — FARS figures for DST paper")
    print("=" * 55)
    print(f"Output dir: {FIG_DIR}\n")

    fig7_fars_event_study()
    fig8_fars_comparison()

    print("\nDone. FARS figures generated.")
