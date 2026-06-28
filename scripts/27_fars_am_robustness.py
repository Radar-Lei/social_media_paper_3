"""
27_fars_am_robustness.py
AM-specific robustness tests for FARS DST analysis.
Addresses reviewer concerns about the AM fatal crash finding (+26%, p=0.007).

Tests:
1. AM-specific event study (daily coefficients for AM fatal crashes)
2. AM-specific pre-trend F-test
3. AM-specific placebo dates (shift DST ±7, ±14 days)
4. AM-specific bandwidth sensitivity (bw=7, 10, 14, 21)
5. AZ-only and HI-only exclusion (DiD dropping AZ, dropping HI)
6. Fall AM results (symmetry check)
7. Fall PM results (complete outcome family)
8. Multiplicity correction: Bonferroni-adjusted p-values for 4 FARS outcomes
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
import json, calendar, os, glob
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
FARS_DIR = BASE_DIR / "data" / "fars"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

YEARS = list(range(2012, 2023))
NON_DST_STATES = {4, 15}  # Arizona, Hawaii
MAX_WINDOW = 21  # largest bandwidth we need

# ============================================================
# STEP 1: Load FARS accident data
# ============================================================
print("=" * 60)
print("STEP 1: Load FARS accident data")
print("=" * 60)

all_accidents = []
for year in YEARS:
    year_dir = FARS_DIR / str(year)
    fpath = year_dir / "accident.csv"
    if not fpath.exists():
        fpath_upper = year_dir / "ACCIDENT.CSV"
        if fpath_upper.exists():
            fpath = fpath_upper
        else:
            print(f"  {year}: no accident.csv found, skipping")
            continue
    try:
        try:
            df = pd.read_csv(fpath, encoding='utf-8-sig', low_memory=False)
        except UnicodeDecodeError:
            df = pd.read_csv(fpath, encoding='latin-1', low_memory=False)
        df.columns = [c.upper().strip().lstrip('\ufeff') for c in df.columns]

        needed = ['STATE', 'MONTH', 'DAY', 'FATALS']
        missing = [c for c in needed if c not in df.columns]
        if missing:
            print(f"  {year}: missing columns {missing}")
            continue

        sub = df[['STATE', 'MONTH', 'DAY', 'FATALS']].copy()
        sub['HOUR'] = df['HOUR'] if 'HOUR' in df.columns else np.nan
        sub['YEAR'] = year
        sub['date'] = pd.to_datetime(
            sub[['YEAR', 'MONTH', 'DAY']].rename(
                columns={'YEAR': 'year', 'MONTH': 'month', 'DAY': 'day'}),
            errors='coerce'
        )
        sub = sub.dropna(subset=['date'])
        all_accidents.append(sub)
        print(f"  {year}: {len(sub):,} crashes")
    except Exception as e:
        print(f"  {year}: error: {e}")

accidents = pd.concat(all_accidents, ignore_index=True)
print(f"\nTotal: {len(accidents):,} fatal crashes across {accidents['YEAR'].nunique()} years")

# ============================================================
# DST transition dates
# ============================================================
def get_dst_dates():
    events = []
    for year in range(2012, 2023):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6] != 0]
        spring = datetime(year, 3, sundays[1])

        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [w[6] for w in nov_cal if w[6] != 0]
        fall = datetime(year, 11, sundays[0])

        events.append({'date': spring, 'type': 'spring', 'year': year})
        events.append({'date': fall, 'type': 'fall', 'year': year})
    return events

dst_events = get_dst_dates()

# ============================================================
# Build state-day panel with max window
# ============================================================
print("\nBuilding state-day panel (window=±21 days)...")

# Pre-aggregate to state-day level for speed
state_day_total = accidents.groupby(['STATE', 'date']).agg(
    fatal_crashes=('FATALS', 'size'),
    fatalities=('FATALS', 'sum')
).reset_index()

am_mask = (accidents['HOUR'] >= 6) & (accidents['HOUR'] < 10)
state_day_am = accidents[am_mask].groupby(['STATE', 'date']).agg(
    fatal_crashes_am=('FATALS', 'size')
).reset_index()

pm_mask = (accidents['HOUR'] >= 16) & (accidents['HOUR'] < 19)
state_day_pm = accidents[pm_mask].groupby(['STATE', 'date']).agg(
    fatal_crashes_pm=('FATALS', 'size')
).reset_index()

all_states = sorted(accidents['STATE'].unique())

rows = []
for ev in dst_events:
    for delta in range(-MAX_WINDOW, MAX_WINDOW + 1):
        d = ev['date'] + timedelta(days=delta)
        d_ts = pd.Timestamp(d)

        day_total = state_day_total[state_day_total['date'] == d_ts]
        day_am = state_day_am[state_day_am['date'] == d_ts]
        day_pm = state_day_pm[state_day_pm['date'] == d_ts]

        for st in all_states:
            st_t = day_total[day_total['STATE'] == st]
            st_a = day_am[day_am['STATE'] == st]
            st_p = day_pm[day_pm['STATE'] == st]

            rows.append({
                'state': st,
                'date': d_ts,
                'year': ev['year'],
                'event_type': ev['type'],
                'delta': delta,
                'post': int(delta >= 0),
                'dst_state': int(st not in NON_DST_STATES),
                'dow': d_ts.dayofweek,
                'fatal_crashes': st_t['fatal_crashes'].values[0] if len(st_t) > 0 else 0,
                'fatal_crashes_am': st_a['fatal_crashes_am'].values[0] if len(st_a) > 0 else 0,
                'fatal_crashes_pm': st_p['fatal_crashes_pm'].values[0] if len(st_p) > 0 else 0,
            })

panel = pd.DataFrame(rows)
print(f"Panel: {len(panel):,} obs, {panel['state'].nunique()} states")

# ============================================================
# Helper: run DiD
# ============================================================
def run_did(data, y_var, label='', cluster_var='state'):
    """Run DiD regression with state, year, DOW FE. Return result dict."""
    df = data.copy()
    df['post_x_dst'] = df['post'] * df['dst_state']

    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    X = pd.concat([
        df[['post', 'post_x_dst']],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)
    y = df[y_var].astype(float)

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df[cluster_var]})

    coef = model.params.get('post_x_dst', np.nan)
    se = model.bse.get('post_x_dst', np.nan)
    t_val = model.tvalues.get('post_x_dst', np.nan)
    p_val = model.pvalues.get('post_x_dst', np.nan)
    ci = model.conf_int().loc['post_x_dst'] if 'post_x_dst' in model.params.index else [np.nan, np.nan]
    mean_y = y.mean()
    pct = (coef / mean_y * 100) if mean_y > 0 else np.nan

    return {
        'label': label,
        'coef': round(float(coef), 4),
        'se': round(float(se), 4),
        't': round(float(t_val), 3),
        'p': round(float(p_val), 4),
        'ci_low': round(float(ci[0]), 4),
        'ci_high': round(float(ci[1]), 4),
        'mean_y': round(float(mean_y), 3),
        'pct_effect': round(float(pct), 2),
        'n': int(len(df)),
        'r2': round(float(model.rsquared), 4),
        'n_clusters': int(df[cluster_var].nunique()),
    }


# ============================================================
# TEST 1: AM-specific event study
# ============================================================
print("\n" + "=" * 60)
print("TEST 1: AM-specific event study (spring, daily coefficients)")
print("=" * 60)

def run_event_study(data, y_var, window=14):
    """Event study: daily delta×dst_state interactions, day -1 as reference.
    Spec: Y_st = Σ_k β_k·1{Day=k}×DST + Σ_k γ_k·1{Day=k} + state_FE + year_FE + dow_FE + ε
    """
    df = data[data['delta'].between(-window, window)].copy()

    # Interaction terms: delta_k = 1{delta==k} × dst_state (treatment effect)
    for d in range(-window, window + 1):
        if d == -1:
            continue
        df[f'delta_{d}'] = ((df['delta'] == d) & (df['dst_state'] == 1)).astype(float)

    delta_cols = [f'delta_{d}' for d in range(-window, window + 1) if d != -1]

    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    X = pd.concat([
        df[delta_cols],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)
    y = df[y_var].astype(float)

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df['state']})

    coefs = []
    for d in range(-window, window + 1):
        if d == -1:
            coefs.append({'delta': d, 'coef': 0.0, 'se': 0.0, 'p': 1.0,
                          'ci_low': 0.0, 'ci_high': 0.0})
            continue
        col = f'delta_{d}'
        if col in model.params.index:
            ci = model.conf_int().loc[col]
            coefs.append({
                'delta': int(d),
                'coef': round(float(model.params[col]), 4),
                'se': round(float(model.bse[col]), 4),
                'p': round(float(model.pvalues[col]), 4),
                'ci_low': round(float(ci[0]), 4),
                'ci_high': round(float(ci[1]), 4),
            })
    return coefs

spring = panel[panel['event_type'] == 'spring']
fall = panel[panel['event_type'] == 'fall']

am_event_study = run_event_study(spring, 'fatal_crashes_am', window=14)

print("  Day | Coef      | SE     | p-value")
print("  " + "-" * 45)
for ec in am_event_study:
    stars = '***' if ec['p'] < 0.01 else ('**' if ec['p'] < 0.05 else ('*' if ec['p'] < 0.1 else ''))
    if ec['delta'] in [-14, -7, -3, -2, -1, 0, 1, 2, 3, 7, 14]:
        print(f"  {ec['delta']:+3d} | {ec['coef']:+.4f}{stars:3s} | {ec['se']:.4f} | {ec['p']:.4f}")


# ============================================================
# TEST 2: AM-specific pre-trend F-test
# ============================================================
print("\n" + "=" * 60)
print("TEST 2: AM-specific pre-trend F-test")
print("=" * 60)

def pre_trend_test(data, y_var, window=14):
    """F-test for joint significance of pre-treatment day×dst interactions."""
    df = data[data['delta'].between(-window, window)].copy()

    pre_deltas = list(range(-window, -1))
    for d in pre_deltas:
        df[f'pre_{d}'] = ((df['delta'] == d) & (df['dst_state'] == 1)).astype(float)
    pre_cols = [f'pre_{d}' for d in pre_deltas]

    df['post_x_dst'] = (df['post'] * df['dst_state']).astype(float)

    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    X = pd.concat([
        df[pre_cols + ['post_x_dst']],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)
    y = df[y_var].astype(float)

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df['state']})

    r_matrix = np.zeros((len(pre_cols), len(model.params)))
    for i, col in enumerate(pre_cols):
        idx = list(model.params.index).index(col)
        r_matrix[i, idx] = 1

    try:
        f_test = model.f_test(r_matrix)
        f_stat = float(f_test.fvalue)
        f_pval = float(f_test.pvalue)
    except Exception:
        f_stat = np.nan
        f_pval = np.nan

    interpretation = ('No evidence of differential pre-trends (parallel trends holds)'
                      if f_pval > 0.1
                      else 'Some evidence of differential pre-trends (concern)')

    result = {
        'f_stat': round(f_stat, 3) if not np.isnan(f_stat) else None,
        'f_pval': round(f_pval, 4) if not np.isnan(f_pval) else None,
        'n_pre_periods': len(pre_cols),
        'interpretation': interpretation,
    }

    print(f"  F-stat: {f_stat:.3f}, p-value: {f_pval:.4f}")
    print(f"  Pre-periods tested: {len(pre_cols)} (days -14 to -2)")
    print(f"  Interpretation: {interpretation}")
    return result

am_pre_trend = pre_trend_test(spring, 'fatal_crashes_am')


# ============================================================
# TEST 3: AM-specific placebo dates
# ============================================================
print("\n" + "=" * 60)
print("TEST 3: AM-specific placebo dates (shift DST ±7, ±14)")
print("=" * 60)

def build_placebo_panel(shift_days, window=14):
    """Build panel with DST date shifted by shift_days."""
    placebo_events = []
    for ev in dst_events:
        if ev['type'] == 'spring':
            placebo_events.append({
                'date': ev['date'] + timedelta(days=shift_days),
                'type': 'spring',
                'year': ev['year'],
            })

    rows = []
    for ev in placebo_events:
        for delta in range(-window, window + 1):
            d = ev['date'] + timedelta(days=delta)
            d_ts = pd.Timestamp(d)

            day_am = state_day_am[state_day_am['date'] == d_ts]

            for st in all_states:
                st_a = day_am[day_am['STATE'] == st]
                rows.append({
                    'state': st,
                    'date': d_ts,
                    'year': ev['year'],
                    'event_type': 'spring',
                    'delta': delta,
                    'post': int(delta >= 0),
                    'dst_state': int(st not in NON_DST_STATES),
                    'dow': d_ts.dayofweek,
                    'fatal_crashes_am': st_a['fatal_crashes_am'].values[0] if len(st_a) > 0 else 0,
                })
    return pd.DataFrame(rows)


placebo_results = {}
for shift in [-14, -7, 7, 14]:
    print(f"\n  Placebo shift = {shift:+d} days:")
    p_panel = build_placebo_panel(shift)
    res = run_did(p_panel, 'fatal_crashes_am', f'Placebo AM shift={shift:+d}d')
    placebo_results[f'shift_{shift:+d}'] = res
    stars = '***' if res['p'] < 0.01 else ('**' if res['p'] < 0.05 else ('*' if res['p'] < 0.1 else ''))
    print(f"    Coef: {res['coef']:+.4f}{stars}, SE: {res['se']:.4f}, p: {res['p']:.4f}, "
          f"effect: {res['pct_effect']:+.2f}%")


# ============================================================
# TEST 4: AM-specific bandwidth sensitivity
# ============================================================
print("\n" + "=" * 60)
print("TEST 4: AM bandwidth sensitivity (bw=7,10,14,21)")
print("=" * 60)

bw_results = {}
for bw in [7, 10, 14, 21]:
    sub = spring[spring['delta'].between(-bw, bw)].copy()
    res = run_did(sub, 'fatal_crashes_am', f'Spring AM bw={bw}')
    bw_results[f'bw_{bw}'] = res
    stars = '***' if res['p'] < 0.01 else ('**' if res['p'] < 0.05 else ('*' if res['p'] < 0.1 else ''))
    print(f"  bw={bw:2d}: coef={res['coef']:+.4f}{stars}, SE={res['se']:.4f}, "
          f"p={res['p']:.4f}, effect={res['pct_effect']:+.2f}%, N={res['n']:,}")


# ============================================================
# TEST 5: AZ-only and HI-only exclusion
# ============================================================
print("\n" + "=" * 60)
print("TEST 5: AZ-only / HI-only exclusion")
print("=" * 60)

# Spring, bw=14 (baseline)
spring_14 = spring[spring['delta'].between(-14, 14)]

# Drop AZ (FIPS=4), keep only HI as control
drop_az = spring_14[spring_14['state'] != 4].copy()
res_drop_az = run_did(drop_az, 'fatal_crashes_am', 'Spring AM (drop AZ, HI-only control)')
print(f"\n  Drop AZ (HI-only control):")
print(f"    Coef: {res_drop_az['coef']:+.4f}, SE: {res_drop_az['se']:.4f}, "
      f"p: {res_drop_az['p']:.4f}, effect: {res_drop_az['pct_effect']:+.2f}%")

# Drop HI (FIPS=15), keep only AZ as control
drop_hi = spring_14[spring_14['state'] != 15].copy()
res_drop_hi = run_did(drop_hi, 'fatal_crashes_am', 'Spring AM (drop HI, AZ-only control)')
print(f"\n  Drop HI (AZ-only control):")
print(f"    Coef: {res_drop_hi['coef']:+.4f}, SE: {res_drop_hi['se']:.4f}, "
      f"p: {res_drop_hi['p']:.4f}, effect: {res_drop_hi['pct_effect']:+.2f}%")

# Also run total fatal crashes for both exclusions for completeness
res_drop_az_total = run_did(drop_az, 'fatal_crashes', 'Spring Total (drop AZ)')
res_drop_hi_total = run_did(drop_hi, 'fatal_crashes', 'Spring Total (drop HI)')
print(f"\n  Drop AZ - Total: coef={res_drop_az_total['coef']:+.4f}, p={res_drop_az_total['p']:.4f}")
print(f"  Drop HI - Total: coef={res_drop_hi_total['coef']:+.4f}, p={res_drop_hi_total['p']:.4f}")


# ============================================================
# TEST 6: Fall AM results (symmetry)
# ============================================================
print("\n" + "=" * 60)
print("TEST 6: Fall AM results (symmetry check)")
print("=" * 60)

fall_14 = fall[fall['delta'].between(-14, 14)]
res_fall_am = run_did(fall_14, 'fatal_crashes_am', 'Fall AM (6-10)')
stars = '***' if res_fall_am['p'] < 0.01 else ('**' if res_fall_am['p'] < 0.05 else ('*' if res_fall_am['p'] < 0.1 else ''))
print(f"\n  Fall AM: coef={res_fall_am['coef']:+.4f}{stars}, SE={res_fall_am['se']:.4f}, "
      f"p={res_fall_am['p']:.4f}, effect={res_fall_am['pct_effect']:+.2f}%")

# Fall AM event study
fall_am_event_study = run_event_study(fall, 'fatal_crashes_am', window=14)
print("\n  Fall AM event study (selected days):")
for ec in fall_am_event_study:
    if ec['delta'] in [-7, -1, 0, 1, 2, 3, 7]:
        stars = '***' if ec['p'] < 0.01 else ('**' if ec['p'] < 0.05 else ('*' if ec['p'] < 0.1 else ''))
        print(f"    {ec['delta']:+3d} | {ec['coef']:+.4f}{stars:3s} | p={ec['p']:.4f}")

# Fall AM pre-trend
fall_am_pre_trend = pre_trend_test(fall, 'fatal_crashes_am')


# ============================================================
# TEST 7: Fall PM results (complete outcome family)
# ============================================================
print("\n" + "=" * 60)
print("TEST 7: Fall PM results")
print("=" * 60)

res_fall_pm = run_did(fall_14, 'fatal_crashes_pm', 'Fall PM (16-19)')
stars = '***' if res_fall_pm['p'] < 0.01 else ('**' if res_fall_pm['p'] < 0.05 else ('*' if res_fall_pm['p'] < 0.1 else ''))
print(f"\n  Fall PM: coef={res_fall_pm['coef']:+.4f}{stars}, SE={res_fall_pm['se']:.4f}, "
      f"p={res_fall_pm['p']:.4f}, effect={res_fall_pm['pct_effect']:+.2f}%")

# Also get spring PM baseline for reference (bw=14)
spring_14 = spring[spring['delta'].between(-14, 14)]
res_spring_pm = run_did(spring_14, 'fatal_crashes_pm', 'Spring PM (16-19)')
print(f"  Spring PM: coef={res_spring_pm['coef']:+.4f}, p={res_spring_pm['p']:.4f}")


# ============================================================
# TEST 8: Multiplicity correction (Bonferroni)
# ============================================================
print("\n" + "=" * 60)
print("TEST 8: Multiplicity correction (Bonferroni)")
print("=" * 60)

# The family: spring total, spring AM, spring PM, fall total
# Use bw=14 (baseline) for all
res_spring_total = run_did(spring_14, 'fatal_crashes', 'Spring Total')
res_fall_total = run_did(fall_14, 'fatal_crashes', 'Fall Total')

family_outcomes = {
    'spring_total': res_spring_total,
    'spring_am': run_did(spring_14, 'fatal_crashes_am', 'Spring AM'),
    'spring_pm': res_spring_pm,
    'fall_total': res_fall_total,
}

n_tests = len(family_outcomes)
print(f"\n  Family of {n_tests} outcomes (Bonferroni correction):")
print(f"  {'Outcome':<20} {'Raw p':>8} {'Bonf. p':>10} {'Sig':>6}")
print("  " + "-" * 48)

bonferroni_results = {}
for key, res in family_outcomes.items():
    raw_p = res['p']
    bonf_p = min(raw_p * n_tests, 1.0)
    sig = '***' if bonf_p < 0.01 else ('**' if bonf_p < 0.05 else ('*' if bonf_p < 0.1 else 'ns'))
    bonferroni_results[key] = {
        'raw_p': round(raw_p, 4),
        'bonferroni_p': round(bonf_p, 4),
        'n_tests': n_tests,
        'coef': res['coef'],
        'se': res['se'],
        'pct_effect': res['pct_effect'],
        'significant_after_correction': bonf_p < 0.05,
    }
    print(f"  {key:<20} {raw_p:>8.4f} {bonf_p:>10.4f} {sig:>6}")

# Also Holm-Bonferroni (step-down, less conservative)
raw_pvals = [(k, family_outcomes[k]['p']) for k in family_outcomes]
raw_pvals_sorted = sorted(raw_pvals, key=lambda x: x[1])
holm_results = {}
for i, (key, raw_p) in enumerate(raw_pvals_sorted):
    holm_p = min(raw_p * (n_tests - i), 1.0)
    # Enforce monotonicity
    if i > 0:
        prev_key = raw_pvals_sorted[i - 1][0]
        holm_p = max(holm_p, holm_results[prev_key]['holm_p'])
    holm_results[key] = {
        'raw_p': round(raw_p, 4),
        'holm_p': round(holm_p, 4),
        'rank': i + 1,
    }

print(f"\n  Holm-Bonferroni (step-down, less conservative):")
for key in ['spring_total', 'spring_am', 'spring_pm', 'fall_total']:
    hr = holm_results[key]
    sig = '**' if hr['holm_p'] < 0.05 else ('*' if hr['holm_p'] < 0.1 else 'ns')
    print(f"  {key:<20} raw_p={hr['raw_p']:.4f} holm_p={hr['holm_p']:.4f} {sig}")


# ============================================================
# Compile and save all results
# ============================================================
print("\n" + "=" * 60)
print("Saving results")
print("=" * 60)

results = {
    'description': 'AM-specific robustness tests for FARS DST analysis',

    # Test 1: AM event study
    'am_event_study_spring': am_event_study,

    # Test 2: AM pre-trend F-test
    'am_pre_trend_ftest_spring': am_pre_trend,

    # Test 3: Placebo dates
    'am_placebo_dates': placebo_results,

    # Test 4: Bandwidth sensitivity
    'am_bandwidth_sensitivity': bw_results,

    # Test 5: AZ/HI exclusion
    'control_state_exclusion': {
        'drop_az_am': res_drop_az,
        'drop_hi_am': res_drop_hi,
        'drop_az_total': res_drop_az_total,
        'drop_hi_total': res_drop_hi_total,
    },

    # Test 6: Fall AM
    'fall_am': {
        'did': res_fall_am,
        'event_study': fall_am_event_study,
        'pre_trend_ftest': fall_am_pre_trend,
    },

    # Test 7: Fall PM
    'fall_pm': {
        'did': res_fall_pm,
    },

    # Test 8: Multiplicity correction
    'multiplicity_correction': {
        'bonferroni': bonferroni_results,
        'holm_bonferroni': holm_results,
        'family_outcomes': list(family_outcomes.keys()),
        'n_tests': n_tests,
    },

    # Reference baselines
    'baselines': {
        'spring_total_bw14': res_spring_total,
        'spring_am_bw14': family_outcomes['spring_am'],
        'spring_pm_bw14': res_spring_pm,
        'fall_total_bw14': res_fall_total,
        'fall_am_bw14': res_fall_am,
        'fall_pm_bw14': res_fall_pm,
    },
}

output_path = RESULTS_DIR / "round5_fars_am_robust.json"
with open(output_path, 'w') as f:
    json.dump(results, f, indent=2, default=str)
print(f"\nResults saved to {output_path}")


# ============================================================
# Final summary
# ============================================================
print("\n" + "=" * 60)
print("FINAL SUMMARY")
print("=" * 60)

print(f"\n1. AM Event Study: {len(am_event_study)} daily coefficients computed")
post_sig = sum(1 for ec in am_event_study if ec['delta'] >= 0 and ec['p'] < 0.05)
pre_sig = sum(1 for ec in am_event_study if ec['delta'] < -1 and ec['p'] < 0.05)
print(f"   Pre-period significant (p<0.05): {pre_sig}/{len([e for e in am_event_study if e['delta'] < -1])}")
print(f"   Post-period significant (p<0.05): {post_sig}/{len([e for e in am_event_study if e['delta'] >= 0])}")

print(f"\n2. AM Pre-trend F-test: F={am_pre_trend['f_stat']}, p={am_pre_trend['f_pval']}")
print(f"   {am_pre_trend['interpretation']}")

print(f"\n3. Placebo dates (AM):")
for shift_key, res in placebo_results.items():
    sig = 'SIG' if res['p'] < 0.05 else 'ns'
    print(f"   {shift_key}: coef={res['coef']:+.4f}, p={res['p']:.4f} [{sig}]")

print(f"\n4. Bandwidth sensitivity (AM):")
for bw_key, res in bw_results.items():
    sig = 'SIG' if res['p'] < 0.05 else 'ns'
    print(f"   {bw_key}: coef={res['coef']:+.4f}, p={res['p']:.4f} [{sig}]")

print(f"\n5. Control state exclusion (AM):")
print(f"   Drop AZ: coef={res_drop_az['coef']:+.4f}, p={res_drop_az['p']:.4f}")
print(f"   Drop HI: coef={res_drop_hi['coef']:+.4f}, p={res_drop_hi['p']:.4f}")

print(f"\n6. Fall AM: coef={res_fall_am['coef']:+.4f}, p={res_fall_am['p']:.4f}, "
      f"effect={res_fall_am['pct_effect']:+.2f}%")

print(f"\n7. Fall PM: coef={res_fall_pm['coef']:+.4f}, p={res_fall_pm['p']:.4f}, "
      f"effect={res_fall_pm['pct_effect']:+.2f}%")

print(f"\n8. Multiplicity correction:")
am_bonf = bonferroni_results['spring_am']
print(f"   Spring AM: raw p={am_bonf['raw_p']}, Bonferroni p={am_bonf['bonferroni_p']}, "
      f"survives={am_bonf['significant_after_correction']}")
am_holm = holm_results['spring_am']
print(f"   Spring AM: Holm p={am_holm['holm_p']}")

print("\nDone!")
