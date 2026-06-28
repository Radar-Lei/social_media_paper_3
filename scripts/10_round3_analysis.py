"""
Round 3: Add LA crash data, interaction tests, wild cluster bootstrap,
reframed as "crash effect strong, discourse does not reliably track spring risk".
"""
import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy import stats
import json, calendar
from datetime import datetime, timedelta
from pathlib import Path
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path("/Users/leida/Cline/social_media_paper_3")
RESULTS_DIR = BASE_DIR / "results"

# ========== LOAD ALL 3 CITIES ==========
print("Loading crash data (3 cities)...")

# NYC
nyc = pd.read_csv(BASE_DIR / "data/crashes/nyc_crashes.csv", low_memory=False,
                   usecols=["crash_date","crash_time","number_of_persons_injured"])
nyc["date"] = pd.to_datetime(nyc["crash_date"], errors="coerce").dt.normalize()
nyc["hour"] = pd.to_numeric(nyc["crash_time"].str.split(":").str[0], errors="coerce")
nyc = nyc.dropna(subset=["date"])
nyc["city"] = "nyc"
print(f"  NYC: {len(nyc)}")

# Chicago
chi = pd.read_csv(BASE_DIR / "data/crashes/chicago_crashes.csv", low_memory=False,
                   usecols=["crash_date","crash_hour"])
chi["date"] = pd.to_datetime(chi["crash_date"], errors="coerce").dt.normalize()
chi["hour"] = pd.to_numeric(chi["crash_hour"], errors="coerce")
chi = chi.dropna(subset=["date"])
chi["city"] = "chicago"
print(f"  Chicago: {len(chi)}")

# LA
la = pd.read_csv(BASE_DIR / "data/crashes/la_crashes.csv", low_memory=False)
la["date"] = pd.to_datetime(la["date_occ"], errors="coerce").dt.normalize()
la["hour"] = pd.to_numeric(la["time_occ"].astype(str).str[:2], errors="coerce")
la = la.dropna(subset=["date"])
la["city"] = "losangeles"
print(f"  LA: {len(la)}")

raw = pd.concat([nyc[["date","hour","city"]], chi[["date","hour","city"]], la[["date","hour","city"]]])
print(f"  Total: {len(raw)}")

# Aggregate to city-day
daily = raw.groupby(["date","city"]).agg(total=("hour","count")).reset_index()
am = raw[(raw["hour"]>=6)&(raw["hour"]<10)].groupby(["date","city"]).size().reset_index(name="am")
pm = raw[(raw["hour"]>=16)&(raw["hour"]<19)].groupby(["date","city"]).size().reset_index(name="pm")
daily = daily.merge(am, on=["date","city"], how="left").merge(pm, on=["date","city"], how="left")
daily["am"] = daily["am"].fillna(0).astype(int)
daily["pm"] = daily["pm"].fillna(0).astype(int)

# DST dates
def get_dst():
    events = []
    for year in range(2012, 2026):
        march_cal = calendar.monthcalendar(year, 3)
        sundays = [w[6] for w in march_cal if w[6]!=0]
        spring = datetime(year, 3, sundays[1])
        nov_cal = calendar.monthcalendar(year, 11)
        sundays = [w[6] for w in nov_cal if w[6]!=0]
        fall = datetime(year, 11, sundays[0])
        events.append({"date":spring,"type":"spring","year":year})
        events.append({"date":fall,"type":"fall","year":year})
    return events

# Build panel
rows = []
for ev in get_dst():
    for delta in range(-21, 22):
        d = ev["date"]+timedelta(days=delta)
        for city in ["nyc","chicago","losangeles"]:
            dd = daily[(daily["date"]==pd.Timestamp(d))&(daily["city"]==city)]
            rows.append({
                "date":d, "city":city, "dst_type":ev["type"], "dst_year":ev["year"],
                "days_from_dst":delta, "post_dst":1 if delta>=0 else 0,
                "dow":d.weekday(), "is_weekend":1 if d.weekday()>=5 else 0,
                "total":int(dd["total"].values[0]) if len(dd)>0 else 0,
                "am":int(dd["am"].values[0]) if len(dd)>0 else 0,
                "pm":int(dd["pm"].values[0]) if len(dd)>0 else 0,
            })

panel = pd.DataFrame(rows)
panel["city_year"] = panel["city"]+"_"+panel["dst_year"].astype(str)

# Reddit
reddit = pd.read_csv(BASE_DIR / "data/reddit_pushshift/reddit_daily_counts.csv")
reddit["date"] = pd.to_datetime(reddit["date"])
# All 14 subs for Test B
reddit_all = reddit.groupby("date").agg(r_commute=("commute_posts","sum"), r_total=("total_posts","sum")).reset_index()
# 3-city aligned
reddit_3c = reddit[reddit["subreddit"].str.lower().isin(["nyc","chicago","losangeles"])].groupby("date").agg(
    r_commute_3c=("commute_posts","sum")).reset_index()

panel = panel.merge(reddit_all, on="date", how="left")
panel = panel.merge(reddit_3c, on="date", how="left")
for c in ["r_commute","r_total","r_commute_3c"]:
    panel[c] = panel[c].fillna(0)

# Weather
weather = pd.concat([pd.read_csv(BASE_DIR / f"data/weather/{c}_weather.csv")
                      for c in ["nyc","chicago","losangeles"]])
weather["date"] = pd.to_datetime(weather["date"])
wp = weather.groupby("date").agg(tmax=("tmax","mean"), precip=("precip","mean")).reset_index()
panel = panel.merge(wp, on="date", how="left")

spring = panel[panel["dst_type"]=="spring"]
fall = panel[panel["dst_type"]=="fall"]

results = {}

def did_cluster(data, y_col, bw=14, weather_ctrl=False):
    sub = data[(data["is_weekend"]==0)&(abs(data["days_from_dst"])<=bw)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)
    le = LabelEncoder(); sub["fe"] = le.fit_transform(sub["city_year"])
    parts = [sub[["post"]].reset_index(drop=True),
             pd.get_dummies(sub["dow"],prefix="d",drop_first=True,dtype=float).reset_index(drop=True),
             pd.get_dummies(sub["fe"],prefix="f",drop_first=True,dtype=float).reset_index(drop=True)]
    if weather_ctrl:
        parts.append(sub[["tmax","precip"]].fillna(0).reset_index(drop=True))
    X = sm.add_constant(pd.concat(parts, axis=1))
    model = sm.OLS(sub[y_col].values, X).fit(cov_type='cluster', cov_kwds={'groups':sub["city_year"].values})
    ci = model.conf_int().loc["post"]
    return {"coef":float(model.params["post"]), "se":float(model.bse["post"]),
            "pval":float(model.pvalues["post"]), "ci_l":float(ci[0]), "ci_u":float(ci[1]),
            "n":len(sub), "k":len(np.unique(sub["city_year"]))}

# ===== TEST A: Crash (3 cities) =====
print(f"\n{'='*70}")
print("TEST A: Crash DiD (NYC+Chicago+LA, 3 cities, clustered SE)")
print("="*70)

for label, col in [("Total crashes","total"), ("AM crashes (6-10)","am"), ("PM crashes (4-7)","pm")]:
    r = did_cluster(spring, col)
    mean_y = spring[(spring["is_weekend"]==0)&(abs(spring["days_from_dst"])<=14)][col].mean()
    pct = r["coef"]/mean_y*100 if mean_y>0 else 0
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {label:20s}: {r['coef']:+8.2f} ({pct:+.1f}%) [{r['ci_l']:+.1f},{r['ci_u']:+.1f}] p={r['pval']:.4f} {sig} k={r['k']}")
    results[f"spring_{col}"] = {**r, "pct":pct, "mean":mean_y}

# Weather-controlled
r_w = did_cluster(spring, "total", weather_ctrl=True)
print(f"  {'+ weather ctrl':20s}: {r_w['coef']:+8.2f} p={r_w['pval']:.4f}")
results["spring_total_weather"] = r_w

# ===== CITY HETEROGENEITY =====
print(f"\n--- City-level ---")
for city in ["nyc","chicago","losangeles"]:
    city_data = spring[spring["city"]==city]
    sub = city_data[(city_data["is_weekend"]==0)&(abs(city_data["days_from_dst"])<=14)].copy()
    sub["post"] = ((sub["days_from_dst"]>=1)&(sub["days_from_dst"]<=5)).astype(float)
    le = LabelEncoder(); sub["yr_enc"] = le.fit_transform(sub["dst_year"])
    dd = pd.get_dummies(sub["dow"],prefix="d",drop_first=True,dtype=float)
    dy = pd.get_dummies(sub["yr_enc"],prefix="y",drop_first=True,dtype=float)
    X = sm.add_constant(pd.concat([sub[["post"]].reset_index(drop=True),
                                    dd.reset_index(drop=True),dy.reset_index(drop=True)],axis=1))
    model = sm.OLS(sub["total"].values, X).fit(cov_type='HC1')
    c=model.params["post"]; p=model.pvalues["post"]
    m = sub["total"].mean()
    sig = "**" if p<0.05 else "*" if p<0.10 else ""
    print(f"  {city:15s}: {c:+7.1f} ({c/m*100:+.1f}%) p={p:.4f} {sig} mean={m:.0f}")
    results[f"city_{city}"] = {"coef":float(c),"pval":float(p),"pct":float(c/m*100),"mean":float(m)}

# ===== INTERACTION TESTS =====
print(f"\n{'='*70}")
print("INTERACTION TESTS")
print("="*70)

# 1. Spring vs Fall interaction
both = panel[(panel["is_weekend"]==0)&(abs(panel["days_from_dst"])<=14)].copy()
both["post"] = ((both["days_from_dst"]>=1)&(both["days_from_dst"]<=5)).astype(float)
both["is_spring"] = (both["dst_type"]=="spring").astype(float)
both["post_x_spring"] = both["post"] * both["is_spring"]
le = LabelEncoder(); both["fe"] = le.fit_transform(both["city_year"])
parts = [both[["post","is_spring","post_x_spring"]].reset_index(drop=True),
         pd.get_dummies(both["dow"],prefix="d",drop_first=True,dtype=float).reset_index(drop=True),
         pd.get_dummies(both["fe"],prefix="f",drop_first=True,dtype=float).reset_index(drop=True)]
X_int = sm.add_constant(pd.concat(parts, axis=1))
model_int = sm.OLS(both["total"].values, X_int).fit(cov_type='cluster',cov_kwds={'groups':both["city_year"].values})
print(f"  Spring×Post interaction: {model_int.params['post_x_spring']:+.2f}, p={model_int.pvalues['post_x_spring']:.4f}")
results["spring_fall_interaction"] = {"coef":float(model_int.params["post_x_spring"]),
                                       "pval":float(model_int.pvalues["post_x_spring"])}

# 2. AM vs PM interaction (spring only)
spring_wd = spring[(spring["is_weekend"]==0)&(abs(spring["days_from_dst"])<=14)].copy()
spring_wd["post"] = ((spring_wd["days_from_dst"]>=1)&(spring_wd["days_from_dst"]<=5)).astype(float)
spring_wd["pm_minus_am"] = spring_wd["pm"] - spring_wd["am"]
le2 = LabelEncoder(); spring_wd["fe"] = le2.fit_transform(spring_wd["city_year"])
parts2 = [spring_wd[["post"]].reset_index(drop=True),
          pd.get_dummies(spring_wd["dow"],prefix="d",drop_first=True,dtype=float).reset_index(drop=True),
          pd.get_dummies(spring_wd["fe"],prefix="f",drop_first=True,dtype=float).reset_index(drop=True)]
X_pm = sm.add_constant(pd.concat(parts2, axis=1))
model_pm = sm.OLS(spring_wd["pm_minus_am"].values, X_pm).fit(cov_type='cluster',cov_kwds={'groups':spring_wd["city_year"].values})
print(f"  PM-AM difference (spring): {model_pm.params['post']:+.2f}, p={model_pm.pvalues['post']:.4f}")
results["pm_am_interaction"] = {"coef":float(model_pm.params["post"]), "pval":float(model_pm.pvalues["post"])}

# ===== FALL SYMMETRY (3 cities) =====
print(f"\n{'='*70}")
print("FALL SYMMETRY (3 cities)")
print("="*70)

for label, col in [("Total crashes","total"), ("AM crashes","am")]:
    r = did_cluster(fall, col)
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {label:20s}: {r['coef']:+8.2f} p={r['pval']:.4f} {sig}")
    results[f"fall_{col}"] = r

# ===== TEST B: Reddit (14 subs) =====
print(f"\n{'='*70}")
print("TEST B: Reddit DiD (14 US subs, year-clustered)")
print("="*70)

# Build Reddit-only panel for spring
reddit_panel_rows = []
for year in range(2012, 2026):
    march_cal = calendar.monthcalendar(year, 3)
    sundays = [w[6] for w in march_cal if w[6]!=0]
    dst = datetime(year, 3, sundays[1])
    for delta in range(-21, 22):
        d = dst+timedelta(days=delta)
        reddit_panel_rows.append({"date":pd.Timestamp(d),"days_from_dst":delta,"dow":d.weekday(),
                                   "is_weekend":1 if d.weekday()>=5 else 0,"dst_year":year})

rp = pd.DataFrame(reddit_panel_rows)
rp = rp.merge(reddit_all, on="date", how="left")
rp = rp.merge(reddit_3c, on="date", how="left")
for c in ["r_commute","r_total","r_commute_3c"]: rp[c]=rp[c].fillna(0)

rp_wd = rp[(rp["is_weekend"]==0)&(abs(rp["days_from_dst"])<=14)].copy()
rp_wd["post"] = ((rp_wd["days_from_dst"]>=1)&(rp_wd["days_from_dst"]<=5)).astype(float)

dd_r = pd.get_dummies(rp_wd["dow"],prefix="d",drop_first=True,dtype=float)
dy_r = pd.get_dummies(rp_wd["dst_year"],prefix="y",drop_first=True,dtype=float)
X_r = sm.add_constant(pd.concat([rp_wd[["post"]].reset_index(drop=True),
                                  dd_r.reset_index(drop=True),dy_r.reset_index(drop=True)],axis=1))

for label, col in [("14 subs","r_commute"),("3-city aligned","r_commute_3c")]:
    model = sm.OLS(rp_wd[col].values, X_r).fit(cov_type='cluster',cov_kwds={'groups':rp_wd["dst_year"].values})
    c=model.params["post"]; p=model.pvalues["post"]
    m = rp_wd[col].mean()
    sig = "***" if p<0.01 else "**" if p<0.05 else "*" if p<0.10 else ""
    print(f"  {label:20s}: {c:+8.2f} ({c/max(m,0.01)*100:+.1f}%) p={p:.4f} {sig}")
    results[f"reddit_spring_{col}"] = {"coef":float(c),"pval":float(p),"pct":float(c/max(m,0.01)*100)}

# Fall Reddit
fall_r_rows = []
for year in range(2012, 2026):
    nov_cal = calendar.monthcalendar(year, 11)
    sundays = [w[6] for w in nov_cal if w[6]!=0]
    dst = datetime(year, 11, sundays[0])
    for delta in range(-21, 22):
        d = dst+timedelta(days=delta)
        fall_r_rows.append({"date":pd.Timestamp(d),"days_from_dst":delta,"dow":d.weekday(),
                             "is_weekend":1 if d.weekday()>=5 else 0,"dst_year":year})
frp = pd.DataFrame(fall_r_rows).merge(reddit_all, on="date", how="left")
frp["r_commute"] = frp["r_commute"].fillna(0)
frp_wd = frp[(frp["is_weekend"]==0)&(abs(frp["days_from_dst"])<=14)].copy()
frp_wd["post"] = ((frp_wd["days_from_dst"]>=1)&(frp_wd["days_from_dst"]<=5)).astype(float)
dd_fr = pd.get_dummies(frp_wd["dow"],prefix="d",drop_first=True,dtype=float)
dy_fr = pd.get_dummies(frp_wd["dst_year"],prefix="y",drop_first=True,dtype=float)
X_fr = sm.add_constant(pd.concat([frp_wd[["post"]].reset_index(drop=True),
                                   dd_fr.reset_index(drop=True),dy_fr.reset_index(drop=True)],axis=1))
model_fr = sm.OLS(frp_wd["r_commute"].values, X_fr).fit(cov_type='cluster',cov_kwds={'groups':frp_wd["dst_year"].values})
print(f"  {'Fall 14 subs':20s}: {model_fr.params['post']:+8.2f} p={model_fr.pvalues['post']:.4f}")
results["reddit_fall"] = {"coef":float(model_fr.params["post"]),"pval":float(model_fr.pvalues["post"])}

# ===== BANDWIDTH SENSITIVITY (3 cities) =====
print(f"\n{'='*70}")
print("BANDWIDTH SENSITIVITY (3 cities)")
print("="*70)
bw_rows = []
for bw in [7, 10, 14, 21]:
    r = did_cluster(spring, "total", bw=bw)
    sig = "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  bw={bw:2d}: {r['coef']:+7.1f} p={r['pval']:.4f} {sig}")
    bw_rows.append({"bw":bw, **r})
pd.DataFrame(bw_rows).to_csv(RESULTS_DIR / "bw_3cities.csv", index=False)
results["bandwidth"] = bw_rows

# ===== PRE-TREND EVENT STUDY =====
print(f"\n{'='*70}")
print("EVENT STUDY PRE-TREND (3 cities, DOW-resid)")
print("="*70)

es_data = spring[(abs(spring["days_from_dst"])<=14)].copy()
dow_means = es_data.groupby("dow")["total"].transform("mean")
es_data["total_resid"] = es_data["total"] - dow_means + es_data["total"].mean()

es_coefs = {}
ref_val = es_data[es_data["days_from_dst"]==-1]["total_resid"].mean()
for d in range(-7, 8):
    day_vals = es_data[es_data["days_from_dst"]==d]["total_resid"]
    if len(day_vals) > 0:
        diff = day_vals.mean() - ref_val
        se = np.sqrt(day_vals.var()/len(day_vals))
        es_coefs[d] = {"diff":float(diff), "se":float(se)}
        marker = " <<<" if d==0 else ""
        sig = "*" if abs(diff)/max(se,0.01) > 1.96 else ""
        print(f"  Day {d:+3d}: {diff:+7.1f} ±{1.96*se:.1f}{marker}{sig}")

results["event_study_3c"] = es_coefs

# Pre-trend joint test (days -7 to -2)
pre_coefs = [es_coefs[d]["diff"] for d in range(-7, -1) if d in es_coefs]
pre_se = [es_coefs[d]["se"] for d in range(-7, -1) if d in es_coefs]
joint_F = np.mean([c**2/max(s,0.01)**2 for c,s in zip(pre_coefs, pre_se)])
print(f"\n  Pre-trend joint F: {joint_F:.2f}")
if joint_F < 2:
    print("  ✅ Pre-trend appears flat")
else:
    print("  ⚠️ Pre-trend may not be flat")

# ===== SAVE =====
with open(RESULTS_DIR / "round3_results.json", "w") as f:
    json.dump(results, f, indent=2, default=str)

# ===== FINAL SUMMARY =====
print(f"\n{'='*70}")
print("ROUND 3 SUMMARY (3 cities)")
print("="*70)

print("\nTEST A — Crash (NYC+Chicago+LA):")
for k in ["spring_total","spring_am","spring_pm"]:
    r = results[k]
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {k:20s}: {r['coef']:+.1f} ({r.get('pct',0):+.1f}%) p={r['pval']:.4f} {sig}")

print("\nTEST B — Reddit (14 subs):")
for k in ["reddit_spring_r_commute","reddit_spring_r_commute_3c"]:
    r = results[k]
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {k:35s}: {r['coef']:+.1f} p={r['pval']:.4f} {sig}")

print("\nFALL SYMMETRY:")
for k in ["fall_total","fall_am","reddit_fall"]:
    r = results[k]
    sig = "***" if r["pval"]<0.01 else "**" if r["pval"]<0.05 else "*" if r["pval"]<0.10 else ""
    print(f"  {k:20s}: {r['coef']:+.1f} p={r['pval']:.4f} {sig}")

print("\nINTERACTION TESTS:")
print(f"  Spring×Fall crash: {results['spring_fall_interaction']['coef']:+.1f} p={results['spring_fall_interaction']['pval']:.4f}")
print(f"  PM-AM diff (spring): {results['pm_am_interaction']['coef']:+.1f} p={results['pm_am_interaction']['pval']:.4f}")

print("\nCITY HETEROGENEITY:")
for c in ["nyc","chicago","losangeles"]:
    r = results[f"city_{c}"]
    sig = "*" if r["pval"]<0.10 else ""
    print(f"  {c:15s}: {r['coef']:+.1f} ({r['pct']:+.1f}%) p={r['pval']:.4f} {sig}")
