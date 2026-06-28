"""
25_fars_analysis.py
National-level FARS (Fatality Analysis Reporting System) analysis.
Downloads fatal crash data from NHTSA, builds state-day panel,
runs DiD with DST-observing vs non-observing states.
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
import json, calendar, os, zipfile, io, glob, time
from datetime import datetime, timedelta
from pathlib import Path
import urllib.request
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
FARS_DIR = BASE_DIR / "data" / "fars"
RESULTS_DIR = BASE_DIR / "results"
FARS_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# STEP 1: Download and extract FARS data
# ============================================================
print("=" * 60)
print("STEP 1: Download FARS accident data (2012-2022)")
print("=" * 60)

YEARS = list(range(2012, 2023))

def download_fars(year):
    """Download FARS CSV zip for a given year."""
    # Try multiple URL patterns
    urls = [
        f"https://static.nhtsa.gov/nhtsa/downloads/FARS/{year}/National/FARS{year}NationalCSV.zip",
        f"https://static.nhtsa.gov/nhtsa/downloads/FARS/{year}/National/FARS{year}NationalCSV.zip",
    ]

    year_dir = FARS_DIR / str(year)
    accident_file = year_dir / "accident.csv"

    # Check if already extracted
    if accident_file.exists():
        print(f"  {year}: already have accident.csv")
        return accident_file

    # Also check uppercase
    accident_upper = year_dir / "ACCIDENT.CSV"
    if accident_upper.exists():
        print(f"  {year}: already have ACCIDENT.CSV")
        return accident_upper

    year_dir.mkdir(parents=True, exist_ok=True)
    zip_path = FARS_DIR / f"FARS{year}.zip"

    for url in urls:
        if zip_path.exists():
            print(f"  {year}: zip already downloaded")
            break
        try:
            print(f"  {year}: downloading from {url}...")
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (research project)'
            })
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()
            with open(zip_path, 'wb') as f:
                f.write(data)
            print(f"  {year}: downloaded {len(data)/1e6:.1f} MB")
            break
        except Exception as e:
            print(f"  {year}: failed with {url}: {e}")
            continue

    if not zip_path.exists():
        print(f"  {year}: DOWNLOAD FAILED")
        return None

    # Extract accident file from zip
    try:
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            # Find accident file (case-insensitive)
            acc_names = [n for n in names if 'accident' in n.lower() and n.lower().endswith('.csv')]
            if not acc_names:
                print(f"  {year}: no accident.csv found in zip. Files: {names[:10]}")
                return None

            target = acc_names[0]
            print(f"  {year}: extracting {target}...")
            # Extract to year directory
            with zf.open(target) as src:
                content = src.read()
            with open(accident_file, 'wb') as dst:
                dst.write(content)
            print(f"  {year}: extracted accident.csv ({len(content)/1e6:.1f} MB)")
            return accident_file
    except Exception as e:
        print(f"  {year}: extraction error: {e}")
        return None


# Download all years
accident_files = {}
for year in YEARS:
    result = download_fars(year)
    if result:
        accident_files[year] = result
    time.sleep(0.5)  # Be polite to NHTSA servers

print(f"\nSuccessfully obtained data for {len(accident_files)} years: {sorted(accident_files.keys())}")

if len(accident_files) == 0:
    print("ERROR: No FARS data downloaded. Cannot proceed.")
    raise SystemExit(1)

# ============================================================
# STEP 2: Load and combine accident data
# ============================================================
print("\n" + "=" * 60)
print("STEP 2: Load and build state-day panel")
print("=" * 60)

all_accidents = []
for year, fpath in sorted(accident_files.items()):
    try:
        # Try utf-8-sig first (handles BOM), fall back to latin-1
        try:
            df = pd.read_csv(fpath, encoding='utf-8-sig', low_memory=False)
        except UnicodeDecodeError:
            df = pd.read_csv(fpath, encoding='latin-1', low_memory=False)
        # Standardize column names to uppercase, strip any remaining BOM/whitespace
        df.columns = [c.upper().strip().lstrip('\ufeff') for c in df.columns]

        # Key columns: STATE, MONTH, DAY, DAY_WEEK, HOUR, FATALS
        needed = ['STATE', 'MONTH', 'DAY', 'FATALS']
        missing = [c for c in needed if c not in df.columns]
        if missing:
            # Try alternative names
            if 'ST_CASE' in df.columns and 'STATE' not in df.columns:
                pass  # STATE should be there
            print(f"  {year}: missing columns {missing}, available: {list(df.columns)[:15]}")
            continue

        sub = df[['STATE', 'MONTH', 'DAY', 'FATALS']].copy()
        # Also get HOUR if available
        if 'HOUR' in df.columns:
            sub['HOUR'] = df['HOUR']
        else:
            sub['HOUR'] = np.nan

        # DAY_WEEK
        if 'DAY_WEEK' in df.columns:
            sub['DAY_WEEK'] = df['DAY_WEEK']

        sub['YEAR'] = year

        # Build date
        sub['date'] = pd.to_datetime(
            sub[['YEAR', 'MONTH', 'DAY']].rename(columns={'YEAR': 'year', 'MONTH': 'month', 'DAY': 'day'}),
            errors='coerce'
        )
        sub = sub.dropna(subset=['date'])

        all_accidents.append(sub)
        print(f"  {year}: {len(sub):,} fatal crashes, {sub['FATALS'].sum():,} fatalities")
    except Exception as e:
        print(f"  {year}: load error: {e}")

accidents = pd.concat(all_accidents, ignore_index=True)
print(f"\nTotal: {len(accidents):,} fatal crashes, {accidents['FATALS'].sum():,} fatalities")
print(f"States: {accidents['STATE'].nunique()}, Years: {accidents['YEAR'].nunique()}")

# ============================================================
# DST transition dates
# ============================================================
def get_dst_dates():
    """Get spring-forward and fall-back DST transition dates."""
    events = []
    for year in range(2012, 2023):
        # Spring forward: 2nd Sunday of March
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6] != 0]
        spring = datetime(year, 3, sundays[1])

        # Fall back: 1st Sunday of November
        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [w[6] for w in nov_cal if w[6] != 0]
        fall = datetime(year, 11, sundays[0])

        events.append({'date': spring, 'type': 'spring', 'year': year})
        events.append({'date': fall, 'type': 'fall', 'year': year})
    return events

dst_events = get_dst_dates()
print("\nDST transition dates:")
for ev in dst_events[:4]:
    print(f"  {ev['year']} {ev['type']}: {ev['date'].strftime('%Y-%m-%d')}")
print("  ...")

# Non-DST states: Arizona (FIPS=4) and Hawaii (FIPS=15)
NON_DST_STATES = {4, 15}

# ============================================================
# Build state-day panel around DST transitions
# ============================================================
WINDOW = 14  # days before/after transition

# Aggregate crashes to state-day level
# Total crashes
state_day_total = accidents.groupby(['STATE', 'date']).agg(
    fatal_crashes=('FATALS', 'size'),
    fatalities=('FATALS', 'sum')
).reset_index()

# AM crashes (6-10)
am_mask = (accidents['HOUR'] >= 6) & (accidents['HOUR'] < 10)
state_day_am = accidents[am_mask].groupby(['STATE', 'date']).agg(
    fatal_crashes_am=('FATALS', 'size'),
    fatalities_am=('FATALS', 'sum')
).reset_index()

# PM crashes (16-19)
pm_mask = (accidents['HOUR'] >= 16) & (accidents['HOUR'] < 19)
state_day_pm = accidents[pm_mask].groupby(['STATE', 'date']).agg(
    fatal_crashes_pm=('FATALS', 'size'),
    fatalities_pm=('FATALS', 'sum')
).reset_index()

# Build panel
rows = []
for ev in dst_events:
    for delta in range(-WINDOW, WINDOW + 1):
        d = ev['date'] + timedelta(days=delta)
        d_ts = pd.Timestamp(d)

        # Get all states for this date
        day_data = state_day_total[state_day_total['date'] == d_ts]
        day_am = state_day_am[state_day_am['date'] == d_ts]
        day_pm = state_day_pm[state_day_pm['date'] == d_ts]

        # All 51 FIPS state codes (1-56, with gaps)
        for st in accidents['STATE'].unique():
            st_total = day_data[day_data['STATE'] == st]
            st_am = day_am[day_am['STATE'] == st]
            st_pm = day_pm[day_pm['STATE'] == st]

            rows.append({
                'state': st,
                'date': d_ts,
                'year': ev['year'],
                'event_type': ev['type'],
                'delta': delta,
                'post': int(delta >= 0),
                'dst_state': int(st not in NON_DST_STATES),
                'dow': d_ts.dayofweek,
                'fatal_crashes': st_total['fatal_crashes'].values[0] if len(st_total) > 0 else 0,
                'fatalities': st_total['fatalities'].values[0] if len(st_total) > 0 else 0,
                'fatal_crashes_am': st_am['fatal_crashes_am'].values[0] if len(st_am) > 0 else 0,
                'fatalities_am': st_am['fatalities_am'].values[0] if len(st_am) > 0 else 0,
                'fatal_crashes_pm': st_pm['fatal_crashes_pm'].values[0] if len(st_pm) > 0 else 0,
                'fatalities_pm': st_pm['fatalities_pm'].values[0] if len(st_pm) > 0 else 0,
            })

panel = pd.DataFrame(rows)
print(f"\nPanel: {len(panel):,} observations (state-days)")
print(f"  States: {panel['state'].nunique()}")
print(f"  DST states: {panel[panel['dst_state']==1]['state'].nunique()}")
print(f"  Non-DST states: {panel[panel['dst_state']==0]['state'].nunique()}")
print(f"  Spring obs: {(panel['event_type']=='spring').sum():,}")
print(f"  Fall obs: {(panel['event_type']=='fall').sum():,}")
print(f"  Mean fatal crashes/state-day: {panel['fatal_crashes'].mean():.2f}")

# ============================================================
# STEP 3: DiD regressions
# ============================================================
print("\n" + "=" * 60)
print("STEP 3: DiD regressions")
print("=" * 60)

def run_did(data, y_var, label, cluster_var='state'):
    """Run DiD regression with state, year, and DOW FE."""
    df = data.copy()

    # Create interaction
    df['post_x_dst'] = df['post'] * df['dst_state']

    # Fixed effects
    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    # Note: dst_state is collinear with state FE (time-invariant), so drop it.
    # State FE absorb the level difference; we only need post and interaction.
    X = pd.concat([
        df[['post', 'post_x_dst']],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)

    y = df[y_var].astype(float)

    # OLS with clustered SE
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df[cluster_var]})

    coef = model.params.get('post_x_dst', np.nan)
    se = model.bse.get('post_x_dst', np.nan)
    t = model.tvalues.get('post_x_dst', np.nan)
    p = model.pvalues.get('post_x_dst', np.nan)
    ci = model.conf_int().loc['post_x_dst'] if 'post_x_dst' in model.params.index else [np.nan, np.nan]

    mean_y = y.mean()
    pct_effect = (coef / mean_y * 100) if mean_y > 0 else np.nan

    result = {
        'label': label,
        'coef': round(coef, 4),
        'se': round(se, 4),
        't': round(t, 3),
        'p': round(p, 4),
        'ci_low': round(ci[0], 4) if not np.isnan(ci[0]) else None,
        'ci_high': round(ci[1], 4) if not np.isnan(ci[1]) else None,
        'mean_y': round(mean_y, 3),
        'pct_effect': round(pct_effect, 2),
        'n': len(df),
        'r2': round(model.rsquared, 4),
        'n_clusters': df[cluster_var].nunique(),
    }

    stars = ''
    if p < 0.01: stars = '***'
    elif p < 0.05: stars = '**'
    elif p < 0.1: stars = '*'

    print(f"\n  {label}:")
    print(f"    DiD coef (post×dst): {coef:.4f}{stars} (SE={se:.4f}, p={p:.4f})")
    print(f"    Mean Y: {mean_y:.3f}, Effect: {pct_effect:+.2f}%")
    print(f"    95% CI: [{ci[0]:.4f}, {ci[1]:.4f}]")
    print(f"    N={len(df):,}, R²={model.rsquared:.4f}, Clusters={df[cluster_var].nunique()}")

    return result


def run_did_no_control(data, y_var, label):
    """Run simple pre-post for DST states only (Smith 2016 approach)."""
    df = data[data['dst_state'] == 1].copy()

    # FE
    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    X = pd.concat([
        df[['post']],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)

    y = df[y_var].astype(float)

    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df['state']})

    coef = model.params.get('post', np.nan)
    se = model.bse.get('post', np.nan)
    p = model.pvalues.get('post', np.nan)
    ci = model.conf_int().loc['post']
    mean_y = y.mean()
    pct_effect = (coef / mean_y * 100) if mean_y > 0 else np.nan

    result = {
        'label': label,
        'coef': round(coef, 4),
        'se': round(se, 4),
        'p': round(p, 4),
        'ci_low': round(ci[0], 4),
        'ci_high': round(ci[1], 4),
        'mean_y': round(mean_y, 3),
        'pct_effect': round(pct_effect, 2),
        'n': len(df),
        'r2': round(model.rsquared, 4),
        'n_clusters': df['state'].nunique(),
    }

    stars = ''
    if p < 0.01: stars = '***'
    elif p < 0.05: stars = '**'
    elif p < 0.1: stars = '*'

    print(f"\n  {label} (no control, DST states only):")
    print(f"    Post coef: {coef:.4f}{stars} (SE={se:.4f}, p={p:.4f})")
    print(f"    Mean Y: {mean_y:.3f}, Effect: {pct_effect:+.2f}%")
    print(f"    95% CI: [{ci[0]:.4f}, {ci[1]:.4f}]")
    print(f"    N={len(df):,}, Clusters={df['state'].nunique()}")

    return result


# --- Spring regressions ---
spring = panel[panel['event_type'] == 'spring']

print("\n--- SPRING (with AZ/HI control) ---")
did_spring_total = run_did(spring, 'fatal_crashes', 'Spring - Total fatal crashes')
did_spring_am = run_did(spring, 'fatal_crashes_am', 'Spring - AM (6-10) fatal crashes')
did_spring_pm = run_did(spring, 'fatal_crashes_pm', 'Spring - PM (16-19) fatal crashes')

# --- Fall regressions ---
fall = panel[panel['event_type'] == 'fall']

print("\n--- FALL (with AZ/HI control) ---")
did_fall_total = run_did(fall, 'fatal_crashes', 'Fall - Total fatal crashes')

# --- No control (Smith 2016 replication) ---
print("\n--- NO CONTROL GROUP (DST states only, Smith 2016 approach) ---")
nc_spring_total = run_did_no_control(spring, 'fatal_crashes', 'Spring - Total (no control)')
nc_spring_am = run_did_no_control(spring, 'fatal_crashes_am', 'Spring - AM (no control)')
nc_spring_pm = run_did_no_control(spring, 'fatal_crashes_pm', 'Spring - PM (no control)')
nc_fall_total = run_did_no_control(fall, 'fatal_crashes', 'Fall - Total (no control)')

# ============================================================
# Event study
# ============================================================
print("\n--- EVENT STUDY (Spring, daily coefficients) ---")

def run_event_study(data, y_var='fatal_crashes'):
    """Event study with daily dummies interacted with dst_state."""
    df = data.copy()

    # Create daily dummies (omit delta=-1 as reference)
    event_coefs = []

    # Create delta dummies interacted with dst_state
    for d in range(-WINDOW, WINDOW + 1):
        if d == -1:
            continue  # reference period
        df[f'delta_{d}'] = ((df['delta'] == d) & (df['dst_state'] == 1)).astype(float)

    delta_cols = [f'delta_{d}' for d in range(-WINDOW, WINDOW + 1) if d != -1]

    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    # dst_state is absorbed by state FE, so drop it
    X = pd.concat([
        df[delta_cols],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)

    y = df[y_var].astype(float)
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df['state']})

    for d in range(-WINDOW, WINDOW + 1):
        if d == -1:
            event_coefs.append({'delta': d, 'coef': 0, 'se': 0, 'p': 1.0, 'ci_low': 0, 'ci_high': 0})
            continue
        col = f'delta_{d}'
        if col in model.params.index:
            ci = model.conf_int().loc[col]
            event_coefs.append({
                'delta': d,
                'coef': round(model.params[col], 4),
                'se': round(model.bse[col], 4),
                'p': round(model.pvalues[col], 4),
                'ci_low': round(ci[0], 4),
                'ci_high': round(ci[1], 4),
            })

    return event_coefs

event_study = run_event_study(spring)
print("  Day | Coef | SE | p-value")
print("  " + "-" * 40)
for ec in event_study:
    stars = ''
    if ec['p'] < 0.01: stars = '***'
    elif ec['p'] < 0.05: stars = '**'
    elif ec['p'] < 0.1: stars = '*'
    if ec['delta'] in [-7, -1, 0, 1, 2, 3, 7]:
        print(f"  {ec['delta']:+3d} | {ec['coef']:+.4f}{stars:3s} | {ec['se']:.4f} | {ec['p']:.4f}")

# ============================================================
# Pre-trend test
# ============================================================
print("\n--- PRE-TREND TEST ---")

def pre_trend_test(data, y_var='fatal_crashes'):
    """F-test for joint significance of pre-treatment day interactions."""
    df = data.copy()

    # Create pre-period dummies interacted with dst_state
    pre_deltas = list(range(-WINDOW, -1))
    for d in pre_deltas:
        df[f'pre_{d}'] = ((df['delta'] == d) & (df['dst_state'] == 1)).astype(float)

    pre_cols = [f'pre_{d}' for d in pre_deltas]

    # Post interaction
    df['post_x_dst'] = (df['post'] * df['dst_state']).astype(float)

    state_dummies = pd.get_dummies(df['state'], prefix='st', drop_first=True).astype(float)
    year_dummies = pd.get_dummies(df['year'], prefix='yr', drop_first=True).astype(float)
    dow_dummies = pd.get_dummies(df['dow'], prefix='dow', drop_first=True).astype(float)

    # dst_state absorbed by state FE
    X = pd.concat([
        df[pre_cols + ['post_x_dst']],
        state_dummies, year_dummies, dow_dummies
    ], axis=1).astype(float)
    X = sm.add_constant(X)

    y = df[y_var].astype(float)
    model = sm.OLS(y, X).fit(cov_type='cluster', cov_kwds={'groups': df['state']})

    # F-test: joint significance of pre-period dummies
    r_matrix = np.zeros((len(pre_cols), len(model.params)))
    for i, col in enumerate(pre_cols):
        idx = list(model.params.index).index(col)
        r_matrix[i, idx] = 1

    try:
        f_test = model.f_test(r_matrix)
        f_stat = float(f_test.fvalue)
        f_pval = float(f_test.pvalue)
    except:
        # Fallback: Wald test
        from numpy.linalg import LinAlgError
        f_stat = np.nan
        f_pval = np.nan

    result = {
        'f_stat': round(f_stat, 3) if not np.isnan(f_stat) else None,
        'f_pval': round(f_pval, 4) if not np.isnan(f_pval) else None,
        'n_pre_periods': len(pre_cols),
        'interpretation': 'No evidence of differential pre-trends (parallel trends holds)'
                          if f_pval > 0.1 else 'Some evidence of differential pre-trends (parallel trends concern)',
    }

    print(f"  F-stat: {f_stat:.3f}, p-value: {f_pval:.4f}")
    print(f"  Pre-periods tested: {len(pre_cols)}")
    print(f"  Interpretation: {result['interpretation']}")

    return result

pre_trend = pre_trend_test(spring)

# ============================================================
# STEP 4: Save results & summary
# ============================================================
print("\n" + "=" * 60)
print("STEP 4: Save results")
print("=" * 60)

# Panel summary
panel_summary = {
    'total_crashes': int(len(accidents)),
    'total_fatalities': int(accidents['FATALS'].sum()),
    'years': sorted(list(accident_files.keys())),
    'n_states': int(panel['state'].nunique()),
    'n_dst_states': int(panel[panel['dst_state'] == 1]['state'].nunique()),
    'n_non_dst_states': int(panel[panel['dst_state'] == 0]['state'].nunique()),
    'non_dst_state_fips': sorted(list(NON_DST_STATES)),
    'panel_obs': int(len(panel)),
    'spring_obs': int((panel['event_type'] == 'spring').sum()),
    'fall_obs': int((panel['event_type'] == 'fall').sum()),
    'window_days': WINDOW,
    'mean_daily_fatal_crashes_per_state': round(panel['fatal_crashes'].mean(), 3),
}

# Comparison table
no_control_comparison = {
    'spring_total': {
        'with_control': {
            'coef': did_spring_total['coef'],
            'se': did_spring_total['se'],
            'p': did_spring_total['p'],
            'pct_effect': did_spring_total['pct_effect'],
        },
        'without_control': {
            'coef': nc_spring_total['coef'],
            'se': nc_spring_total['se'],
            'p': nc_spring_total['p'],
            'pct_effect': nc_spring_total['pct_effect'],
        },
    },
    'spring_am': {
        'with_control': {
            'coef': did_spring_am['coef'],
            'se': did_spring_am['se'],
            'p': did_spring_am['p'],
            'pct_effect': did_spring_am['pct_effect'],
        },
        'without_control': {
            'coef': nc_spring_am['coef'],
            'se': nc_spring_am['se'],
            'p': nc_spring_am['p'],
            'pct_effect': nc_spring_am['pct_effect'],
        },
    },
    'spring_pm': {
        'with_control': {
            'coef': did_spring_pm['coef'],
            'se': did_spring_pm['se'],
            'p': did_spring_pm['p'],
            'pct_effect': did_spring_pm['pct_effect'],
        },
        'without_control': {
            'coef': nc_spring_pm['coef'],
            'se': nc_spring_pm['se'],
            'p': nc_spring_pm['p'],
            'pct_effect': nc_spring_pm['pct_effect'],
        },
    },
    'fall_total': {
        'with_control': {
            'coef': did_fall_total['coef'],
            'se': did_fall_total['se'],
            'p': did_fall_total['p'],
            'pct_effect': did_fall_total['pct_effect'],
        },
        'without_control': {
            'coef': nc_fall_total['coef'],
            'se': nc_fall_total['se'],
            'p': nc_fall_total['p'],
            'pct_effect': nc_fall_total['pct_effect'],
        },
    },
    'interpretation': (
        'Comparison of DiD (with AZ/HI control) vs simple pre-post (DST states only). '
        'The DiD approach isolates the DST effect from general time trends by using '
        'non-DST states as a counterfactual.'
    ),
}

# Convert event study to serializable format
event_study_serializable = []
for ec in event_study:
    event_study_serializable.append({k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in ec.items()})

results = {
    'panel_summary': panel_summary,
    'did_spring_total': did_spring_total,
    'did_spring_am': did_spring_am,
    'did_spring_pm': did_spring_pm,
    'did_fall_total': did_fall_total,
    'event_study': event_study_serializable,
    'pre_trend_test': pre_trend,
    'no_control_comparison': no_control_comparison,
}

output_path = RESULTS_DIR / "round5_fars.json"
with open(output_path, 'w') as f:
    json.dump(results, f, indent=2, default=str)
print(f"\nResults saved to {output_path}")

# ============================================================
# Print summary comparison
# ============================================================
print("\n" + "=" * 60)
print("SUMMARY: With-Control (DiD) vs Without-Control (Pre-Post)")
print("=" * 60)
print(f"{'Specification':<30} {'DiD Coef':>10} {'DiD p':>8} {'PrePost Coef':>12} {'PrePost p':>10}")
print("-" * 72)

for spec, label in [
    ('spring_total', 'Spring Total'),
    ('spring_am', 'Spring AM (6-10)'),
    ('spring_pm', 'Spring PM (16-19)'),
    ('fall_total', 'Fall Total'),
]:
    wc = no_control_comparison[spec]['with_control']
    nc = no_control_comparison[spec]['without_control']

    wc_star = '***' if wc['p']<0.01 else ('**' if wc['p']<0.05 else ('*' if wc['p']<0.1 else ''))
    nc_star = '***' if nc['p']<0.01 else ('**' if nc['p']<0.05 else ('*' if nc['p']<0.1 else ''))

    print(f"{label:<30} {wc['coef']:>8.4f}{wc_star:<2s} {wc['p']:>8.4f} {nc['coef']:>10.4f}{nc_star:<2s} {nc['p']:>10.4f}")

print(f"\nPre-trend test (spring): F={pre_trend['f_stat']}, p={pre_trend['f_pval']}")
print(f"  {pre_trend['interpretation']}")

print(f"\nPanel: {panel_summary['n_states']} states, {panel_summary['years'][0]}-{panel_summary['years'][-1]}")
print(f"DST states: {panel_summary['n_dst_states']}, Control (AZ+HI): {panel_summary['n_non_dst_states']}")
print(f"Total fatal crashes in FARS: {panel_summary['total_crashes']:,}")
print("\nDone!")
