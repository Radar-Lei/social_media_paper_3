"""
28_fars_am_event_study_fig.py
Publication-quality figure for FARS AM event study (spring, 6–10 AM fatal crashes).
Fig 9: AM-specific event study showing daily DiD coefficients with 95% CI,
        annotated with pre-trend F=0.90, p=0.559, and day +14 outlier.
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
AM_JSON = BASE / "results" / "round5_fars_am_robust.json"
FIG_DIR = BASE / "figures"
FIG_DIR.mkdir(exist_ok=True)

# ============================================================
# STYLE (matches 26_fars_figures.py)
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

C_DST   = "#0072B2"   # blue
C_SIG   = "#CC79A7"   # pink/mauve (significant)
C_OUT   = "#D55E00"   # red-orange (outlier day +14)
C_GRAY  = "#999999"   # gray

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
with open(AM_JSON) as f:
    R = json.load(f)

es     = R["am_event_study_spring"]
pre_ft = R["am_pre_trend_ftest_spring"]

days  = [e["delta"]   for e in es]
coefs = [e["coef"]    for e in es]
ci_l  = [e["ci_low"]  for e in es]
ci_u  = [e["ci_high"] for e in es]
pvals = [e["p"]       for e in es]

pre_f = pre_ft["f_stat"]
pre_p = pre_ft["f_pval"]


# ============================================================
# FIG 9: FARS AM Event Study (Spring, 6–10 AM)
# ============================================================
def fig9_am_event_study():
    print("Generating Fig 9: FARS AM event study...")

    fig, ax = plt.subplots(figsize=(3.5, 3.3))
    fig.subplots_adjust(bottom=0.24)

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
        outlier = (d == 14)
        if outlier:
            color = C_OUT
        elif sig:
            color = C_SIG
        else:
            color = C_DST

        ax.errorbar(d, coefs[i],
                    yerr=[[coefs[i] - ci_l[i]], [ci_u[i] - coefs[i]]],
                    fmt="o", color=color, ms=4, capsize=2.5,
                    lw=1.0, elinewidth=0.8, zorder=4)

    # Annotate day +14 outlier
    idx14 = days.index(14)
    ax.annotate(
        f"Day +14: $-$38%\n$p$ = 0.008\n(spring break / end-of-month)",
        xy=(14, coefs[idx14]),
        xytext=(9.5, -0.18),
        fontsize=5.5,
        arrowprops=dict(arrowstyle="->", color=C_OUT, lw=0.9),
        color=C_OUT,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                  edgecolor=C_OUT, alpha=0.85),
    )

    # Pre-trend annotation (upper-left inside axes)
    ax.text(0.03, 0.97,
            f"Pre-trend $F$ = {pre_f:.2f}, $p$ = {pre_p:.3f}",
            transform=ax.transAxes, fontsize=6, va="top",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                      edgecolor="gray", alpha=0.85))

    # Legend (bottom center, below pre-trend)
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_DST,
               ms=4, label="Coef. (n.s., 95% CI)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_SIG,
               ms=4, label="Coef. (sig., 95% CI)"),
        Line2D([0], [0], marker='o', color='w', markerfacecolor=C_OUT,
               ms=4, label="Day +14 outlier"),
        Line2D([0], [0], marker='s', color='w', markerfacecolor=C_GRAY,
               ms=5, label="Reference (day $-$1)"),
        Line2D([0], [0], color=C_GRAY, lw=1.2, ls="--", label="DST day 0"),
    ]
    fig.legend(handles=legend_elements, loc="lower center",
               ncol=3, framealpha=0.9, fontsize=5.5,
               bbox_to_anchor=(0.5, 0.01))

    ax.set_xlabel("Days from Spring DST Transition", fontsize=7, labelpad=8)
    ax.set_ylabel("Coefficient (day $\\times$ DST-state interaction)", fontsize=7)
    ax.set_title(
        "FARS AM Event Study: Spring DST and Morning (6\u201310 AM) Fatal Crashes\n"
        "(51 states, 2012\u20132022, AZ+HI as control)",
        fontweight="bold",
        fontsize=8,
    )
    ax.set_xlim(-15, 15)

    save_fig(fig, "fig9_fars_am_event_study")


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("28_fars_am_event_study_fig.py  — FARS AM event study figure")
    print("=" * 60)
    print(f"Output dir: {FIG_DIR}\n")

    fig9_am_event_study()

    print("\nDone. Fig 9 generated.")
