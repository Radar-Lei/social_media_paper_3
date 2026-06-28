"""
Formal RD estimation using Python rdrobust package.
"""

import pandas as pd
import numpy as np
from rdrobust import rdrobust, rdplot
import json
from pathlib import Path
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
PANEL_FILE = BASE_DIR / "data" / "analysis" / "full_dst_panel.csv"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def run_rd(y, x, label, bw=None):
    """Run rdrobust and return results dict."""
    try:
        if bw:
            result = rdrobust(y, x, c=0, kernel='triangular', h=bw)
        else:
            result = rdrobust(y, x, c=0, kernel='triangular', bwselect='mserd')

        coef = float(result.coef.iloc[0])  # conventional
        coef_bc = float(result.coef.iloc[1])  # bias-corrected
        se_robust = float(result.se.iloc[2])  # robust SE
        pv_robust = float(result.pv.iloc[2])  # robust p-value
        ci_l = float(result.ci.iloc[2, 0])  # robust CI lower
        ci_u = float(result.ci.iloc[2, 1])  # robust CI upper
        bw_used = float(result.bws.iloc[0, 0])
        n_left = int(result.N_h.iloc[0])
        n_right = int(result.N_h.iloc[1])

        print(f"\n  {label}:")
        print(f"    Coef (conventional): {coef:.4f}")
        print(f"    Coef (bias-corrected): {coef_bc:.4f}")
        print(f"    Robust SE: {se_robust:.4f}")
        print(f"    Robust p-value: {pv_robust:.4f}")
        print(f"    Robust 95% CI: [{ci_l:.4f}, {ci_u:.4f}]")
        print(f"    Bandwidth: {bw_used:.1f} days")
        print(f"    N (left/right): {n_left}/{n_right}")

        sig = "***" if pv_robust < 0.01 else "**" if pv_robust < 0.05 else "*" if pv_robust < 0.10 else ""
        print(f"    Significance: {sig}")

        return {
            "coef": coef,
            "coef_bc": coef_bc,
            "se_robust": se_robust,
            "pv_robust": pv_robust,
            "ci_lower": ci_l,
            "ci_upper": ci_u,
            "bw": bw_used,
            "n_left": n_left,
            "n_right": n_right,
            "significant_10": pv_robust < 0.10,
            "significant_05": pv_robust < 0.05,
        }
    except Exception as e:
        print(f"\n  {label}: FAILED — {e}")
        return None


def main():
    print("=" * 60)
    print("FORMAL RD ESTIMATION (rdrobust)")
    print("=" * 60)

    panel = pd.read_csv(PANEL_FILE)
    panel["date"] = pd.to_datetime(panel["date"])

    results = {}

    # ============================================
    # 1. SPRING FORWARD — Primary Analysis
    # ============================================
    print("\n" + "=" * 60)
    print("1. SPRING FORWARD")
    print("=" * 60)

    spring = panel[panel["dst_type"] == "spring_forward"].copy()

    # 1a. Total crashes
    r = run_rd(spring["crash_total"].values, spring["days_from_dst"].values,
               "Total Crashes (all days)")
    if r: results["spring_crash_total"] = r

    # 1b. AM crashes
    r = run_rd(spring["crash_am"].values, spring["days_from_dst"].values,
               "AM Crashes 6-10 AM (all days)")
    if r: results["spring_crash_am"] = r

    # 1c. Reddit commute
    r = run_rd(spring["reddit_commute"].values, spring["days_from_dst"].values,
               "Reddit Commute Posts (all days)")
    if r: results["spring_reddit_commute"] = r

    # 1d. Reddit total (as context)
    r = run_rd(spring["reddit_total"].values, spring["days_from_dst"].values,
               "Reddit Total Posts (all days)")
    if r: results["spring_reddit_total"] = r

    # 1e. Weekday-only subsets
    spring_wd = spring[spring["is_weekend"] == 0]
    print("\n--- Weekday-only ---")

    r = run_rd(spring_wd["crash_total"].values, spring_wd["days_from_dst"].values,
               "Total Crashes (weekdays only)")
    if r: results["spring_crash_total_wd"] = r

    r = run_rd(spring_wd["crash_am"].values, spring_wd["days_from_dst"].values,
               "AM Crashes (weekdays only)")
    if r: results["spring_crash_am_wd"] = r

    r = run_rd(spring_wd["reddit_commute"].values, spring_wd["days_from_dst"].values,
               "Reddit Commute (weekdays only)")
    if r: results["spring_reddit_commute_wd"] = r

    # ============================================
    # 2. FALL BACK — Falsification
    # ============================================
    print("\n" + "=" * 60)
    print("2. FALL BACK (Falsification)")
    print("=" * 60)

    fall = panel[panel["dst_type"] == "fall_back"].copy()

    r = run_rd(fall["crash_total"].values, fall["days_from_dst"].values,
               "Total Crashes (all days)")
    if r: results["fall_crash_total"] = r

    r = run_rd(fall["crash_am"].values, fall["days_from_dst"].values,
               "AM Crashes (all days)")
    if r: results["fall_crash_am"] = r

    r = run_rd(fall["reddit_commute"].values, fall["days_from_dst"].values,
               "Reddit Commute Posts (all days)")
    if r: results["fall_reddit_commute"] = r

    # ============================================
    # 3. BANDWIDTH SENSITIVITY (Spring)
    # ============================================
    print("\n" + "=" * 60)
    print("3. BANDWIDTH SENSITIVITY (Spring)")
    print("=" * 60)

    bw_results = []
    for h in [5, 7, 10, 14, 21]:
        sub = spring[abs(spring["days_from_dst"]) <= h]
        if len(sub) > 10:
            print(f"\n  Bandwidth = {h} days (n={len(sub)}):")

            r_crash = run_rd(sub["crash_total"].values, sub["days_from_dst"].values,
                             f"  Crashes (h={h})", bw=h)
            r_reddit = run_rd(sub["reddit_commute"].values, sub["days_from_dst"].values,
                              f"  Reddit (h={h})", bw=h)

            row = {"bandwidth": h, "n": len(sub)}
            if r_crash:
                row["crash_coef"] = r_crash["coef_bc"]
                row["crash_pv"] = r_crash["pv_robust"]
            if r_reddit:
                row["reddit_coef"] = r_reddit["coef_bc"]
                row["reddit_pv"] = r_reddit["pv_robust"]
            bw_results.append(row)

    bw_df = pd.DataFrame(bw_results)
    bw_df.to_csv(RESULTS_DIR / "bandwidth_sensitivity.csv", index=False)
    print(f"\n{bw_df.to_string()}")

    # ============================================
    # 4. PLACEBO TEST: Non-commute posts
    # ============================================
    print("\n" + "=" * 60)
    print("4. PLACEBO TEST")
    print("=" * 60)

    spring["non_commute"] = spring["reddit_total"] - spring["reddit_commute"]
    r = run_rd(spring["non_commute"].values, spring["days_from_dst"].values,
               "Non-Commute Posts (PLACEBO)")
    if r: results["placebo_non_commute"] = r

    # PM crashes as mechanism check
    r = run_rd(spring["crash_pm"].values, spring["days_from_dst"].values,
               "PM Crashes 4-7 PM (mechanism check)")
    if r: results["spring_crash_pm"] = r

    # ============================================
    # 5. RD PLOTS
    # ============================================
    print("\n" + "=" * 60)
    print("5. GENERATING RD PLOTS")
    print("=" * 60)

    try:
        fig = rdplot(spring["crash_total"].values, spring["days_from_dst"].values,
                     c=0, title="Traffic Crashes around Spring DST Transition",
                     x_label="Days from DST (Spring Forward)",
                     y_label="Daily Crash Count (NYC + Chicago)")
        fig.figure.savefig(str(FIGURES_DIR / "fig1_rd_crash_spring.pdf"), bbox_inches="tight", dpi=300)
        fig.figure.savefig(str(FIGURES_DIR / "fig1_rd_crash_spring.png"), bbox_inches="tight", dpi=300)
        print("  fig1_rd_crash_spring saved")
    except Exception as e:
        print(f"  RD plot crash failed: {e}")

    try:
        fig = rdplot(spring["reddit_commute"].values, spring["days_from_dst"].values,
                     c=0, title="Reddit Commute Posts around Spring DST Transition",
                     x_label="Days from DST (Spring Forward)",
                     y_label="Daily Commute Post Count (14 subs)")
        fig.figure.savefig(str(FIGURES_DIR / "fig2_rd_reddit_spring.pdf"), bbox_inches="tight", dpi=300)
        fig.figure.savefig(str(FIGURES_DIR / "fig2_rd_reddit_spring.png"), bbox_inches="tight", dpi=300)
        print("  fig2_rd_reddit_spring saved")
    except Exception as e:
        print(f"  RD plot reddit failed: {e}")

    try:
        fig = rdplot(spring["crash_am"].values, spring["days_from_dst"].values,
                     c=0, title="AM Crashes (6-10 AM) around Spring DST",
                     x_label="Days from DST (Spring Forward)",
                     y_label="Daily AM Crash Count")
        fig.figure.savefig(str(FIGURES_DIR / "fig3_rd_am_crash_spring.pdf"), bbox_inches="tight", dpi=300)
        fig.figure.savefig(str(FIGURES_DIR / "fig3_rd_am_crash_spring.png"), bbox_inches="tight", dpi=300)
        print("  fig3_rd_am_crash_spring saved")
    except Exception as e:
        print(f"  RD plot AM crash failed: {e}")

    # ============================================
    # 6. SAVE ALL RESULTS
    # ============================================
    with open(RESULTS_DIR / "rd_results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\n{'='*60}")
    print("EXECUTIVE SUMMARY")
    print(f"{'='*60}")

    for key in ["spring_crash_total", "spring_crash_am", "spring_reddit_commute",
                "spring_crash_total_wd", "spring_crash_am_wd", "spring_reddit_commute_wd",
                "fall_crash_total", "fall_crash_am", "fall_reddit_commute",
                "placebo_non_commute"]:
        if key in results:
            r = results[key]
            sig = "***" if r["pv_robust"] < 0.01 else "**" if r["pv_robust"] < 0.05 else "*" if r["pv_robust"] < 0.10 else ""
            print(f"  {key:35s}: coef={r['coef_bc']:+8.2f}  p={r['pv_robust']:.4f} {sig}")

    # Discourse/crash ratio
    if "spring_crash_total" in results and "spring_reddit_commute" in results:
        crash_coef = results["spring_crash_total"]["coef_bc"]
        reddit_coef = results["spring_reddit_commute"]["coef_bc"]
        if crash_coef != 0:
            # Standardize
            crash_mean = spring["crash_total"].mean()
            reddit_mean = spring["reddit_commute"].mean()
            ratio = (reddit_coef / reddit_mean) / (crash_coef / crash_mean)
            print(f"\n  Standardized discourse/crash ratio: {ratio:.2f}")
            if ratio > 1:
                print("  → Social media AMPLIFIES the safety shock")
            elif ratio < 1:
                print("  → Social media ATTENUATES the safety shock")
            else:
                print("  → Social media MIRRORS the safety shock")


if __name__ == "__main__":
    main()
