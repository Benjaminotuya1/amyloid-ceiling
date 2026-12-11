# -*- coding: utf-8 -*-
"""Paper 4 upgrade: patient-level tank decomposition, empirical trial simulation, arm meta-regression.

Inputs: ADNIMERGE2 .rda tables on the local disk.
Outputs: results/*.csv and a printed summary.
"""
import os, sys, math, json
import numpy as np
import pandas as pd
import rdata

BASE = r"C:\Users\otuya\Downloads\Compressed\ADNIMERGE2\ADNIMERGE2\data"
OUT = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\016_Amyloid_Transfer_Function\Paper4_Ceiling\results"
os.makedirs(OUT, exist_ok=True)

K = 0.0053          # CDR-SB points per year per Centiloid (Paper 4)
THRESH = 25.0       # Centiloid positivity threshold
RECUM = 2.7         # CL per year, off-drug re-accumulation


def load(name):
    conv = rdata.conversion.convert(rdata.parser.parse_file(os.path.join(BASE, name + ".rda")))
    k = list(conv.keys())[0]
    df = conv[k]
    return df.copy() if isinstance(df, pd.DataFrame) else pd.DataFrame(df)


def num(s):
    return pd.to_numeric(s, errors="coerce")


def dt(col):
    """ADNI dates arrive as R Date = integer days since 1970-01-01, or as strings."""
    v = pd.to_numeric(col, errors="coerce")
    if v.notna().mean() > 0.9:
        return pd.Timestamp("1970-01-01") + pd.to_timedelta(v, unit="D")
    return pd.to_datetime(col, errors="coerce", format="mixed")


# ------------------------------------------------------------------ cohort
cdr = load("CDR")
cdr["RID"] = num(cdr["RID"]); cdr["CDRSB"] = num(cdr["CDRSB"]); cdr["date"] = dt(cdr["VISDATE"])
cdr = cdr.dropna(subset=["RID", "CDRSB", "date"]).sort_values(["RID", "date"])
cdr = cdr.drop_duplicates(["RID", "date"], keep="last")

amy = load("UCBERKELEY_AMY_6MM")
amy["RID"] = num(amy["RID"]); amy["CL"] = num(amy["CENTILOIDS"]); amy["date"] = dt(amy["SCANDATE"])
amy = amy.dropna(subset=["RID", "CL", "date"]).sort_values(["RID", "date"])

dx = load("DXSUM")
dx["RID"] = num(dx["RID"]); dx["date"] = dt(dx["EXAMDATE"])
dx["DIAG"] = dx["DIAGNOSIS"].astype("string")
dx = dx.dropna(subset=["RID", "date"]).sort_values(["RID", "date"])

csf = load("UPENNBIOMK_MASTER")
csf["RID"] = num(csf["RID"]); csf["PTAU"] = num(csf["PTAU"]); csf["date"] = dt(csf["DRAWDTE"])
csf = csf.dropna(subset=["RID", "PTAU", "date"]).sort_values(["RID", "date"])

wmh = load("UCD_WMH")
wmh["RID"] = num(wmh["RID"]); wmh["WMH"] = num(wmh["TOTAL_WMH"]); wmh["BRAIN"] = num(wmh["TOTAL_BRAIN"])
wmh["date"] = dt(wmh["EXAMDATE"])
wmh = wmh.dropna(subset=["RID", "WMH", "date"]).sort_values(["RID", "date"])

# per-subject baseline and slope
recs = []
for rid, g in cdr.groupby("RID"):
    if len(g) < 3:
        continue
    t = (g["date"] - g["date"].iloc[0]).dt.days.values / 365.25
    if t.max() < 1.5:
        continue
    slope, intercept = np.polyfit(t, g["CDRSB"].values, 1)
    recs.append({"RID": rid, "cdrsb0": float(g["CDRSB"].iloc[0]), "t0": g["date"].iloc[0],
                 "slope": float(slope), "n_visits": len(g), "span_yr": float(t.max())})
sub = pd.DataFrame(recs)


def nearest(df, rid, t0, col, tol_days=400):
    g = df[df["RID"] == rid]
    if g.empty:
        return np.nan
    d = (g["date"] - t0).abs().dt.days
    j = d.idxmin()
    return g.loc[j, col] if d.loc[j] <= tol_days else np.nan


sub["CL"] = [nearest(amy, r.RID, r.t0, "CL") for r in sub.itertuples()]
sub["PTAU"] = [nearest(csf, r.RID, r.t0, "PTAU") for r in sub.itertuples()]
sub["WMH_pct"] = [nearest(wmh, r.RID, r.t0, "WMH") for r in sub.itertuples()]
sub["DIAG"] = [nearest(dx, r.RID, r.t0, "DIAG") for r in sub.itertuples()]
# WMH as percent of brain
for i, r in enumerate(sub.itertuples()):
    if pd.notna(r.WMH_pct):
        g = wmh[(wmh["RID"] == r.RID)]
        d = (g["date"] - r.t0).abs().dt.days
        sub.at[i, "WMH_pct"] = 100 * r.WMH_pct / g.loc[d.idxmin(), "BRAIN"]

sub["amyloid_pos"] = (sub["CL"] >= THRESH).astype(float)
print(f"subjects with usable slopes: {len(sub)}")
print(f"  amyloid measured: {sub['CL'].notna().sum()}, p-tau: {sub['PTAU'].notna().sum()}, WMH: {sub['WMH_pct'].notna().sum()}")
print(sub.groupby("amyloid_pos")["slope"].describe().round(3))

# ------------------------------------------------------------------ decomposition
coh = sub.dropna(subset=["CL", "slope"]).copy()
coh["reachable"] = K * np.clip(coh["CL"] - THRESH, 0, None)   # points/yr the tank can supply
coh["share_reachable"] = coh["reachable"] / coh["slope"].replace(0, np.nan)

print("\n== A. tank decomposition ==")
print(f"n = {len(coh)}, amyloid-positive = {int(coh['amyloid_pos'].sum())}")
pos0 = coh[coh["amyloid_pos"] == 1]
print("amyloid-positive: baseline CL mean %.1f median %.1f, sd %.1f; slope mean %.2f sd %.2f"
      % (pos0["CL"].mean(), pos0["CL"].median(), pos0["CL"].std(), pos0["slope"].mean(), pos0["slope"].std()))
print("reachable decline (pts/yr) in amyloid-positive: mean %.2f median %.2f, IQR %.2f-%.2f"
      % (pos0["reachable"].mean(), pos0["reachable"].median(),
         pos0["reachable"].quantile(.25), pos0["reachable"].quantile(.75)))
print("share of own observed decline that is amyloid-reachable (amyloid-positive): median %.2f" % pos0["share_reachable"].median())
for thr in [0.2, 0.3, 0.4, 0.5]:
    frac = (pos0["share_reachable"] >= thr).mean()
    print(f"  amyloid-positive with reachable >= {thr:.0%} of their own decline: {100*frac:.1f}%")
print("  amyloid-positive with slope <= 0 (stable/improving, i.e. no decline to buy back): %.1f%%"
      % (100 * (pos0["slope"] <= 0).mean()))

# regression: slope ~ CL + ptau + WMH
reg = coh.dropna(subset=["PTAU", "WMH_pct"]).copy()
reg["log_ptau"] = np.log(reg["PTAU"])
cols = ["CL", "log_ptau", "WMH_pct"]


def fit(d, use):
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in use])
    y = d["slope"].values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    return beta, 1 - resid.var() / y.var()


beta, r2 = fit(reg, cols)
print("\n== B. slope ~ amyloid + log(p-tau) + WMH ==")
print(f"n = {len(reg)}, R2 = {r2:.3f}")
names = ["intercept", "amyloid (CL)", "log p-tau", "WMH %"]
for n_, b in zip(names, beta):
    print(f"  {n_:>12}: {b:+.4f}")
# unique (semipartial) share of explained variance
uniq = {}
for c in cols:
    _, r2_wo = fit(reg, [x for x in cols if x != c])
    uniq[c] = r2 - r2_wo
print("  unique share of slope variance:",
      {k: f"{100*v:.1f}%" for k, v in uniq.items()},
      f"shared {100*(r2 - sum(uniq.values())):.1f}%")
# calibrated contribution: predicted decline in the amyloid-positive group, above the intercept
pos = reg[reg["amyloid_pos"] == 1]
print("  amyloid-positive: mean slope %.2f; predicted component per pts/yr: amyloid %.2f, p-tau %.2f, WMH %.2f"
      % (pos["slope"].mean(), beta[1] * pos["CL"].mean(), beta[2] * pos["log_ptau"].mean(), beta[3] * pos["WMH_pct"].mean()))

# ------------------------------------------------------------------ trial simulation
print("\n== C. empirical trial simulation, 24 months ==")
elig = coh[(coh["amyloid_pos"] == 1) & (coh["cdrsb0"] >= 0.5) & (coh["cdrsb0"] <= 1.0) & (coh["DIAG"].isin(["MCI", "Dementia"]))]
print(f"trial-like participants: {len(elig)}")
if len(elig) >= 20:
    print(f"  slope mean {elig['slope'].mean():.2f}, sd {elig['slope'].std():.2f}; CL mean {elig['CL'].mean():.1f}")
two_yr = 2 * elig["slope"].values
sd2 = two_yr.std(ddof=1)
print(f"empirical 24-month change: mean {two_yr.mean():.2f}, sd {sd2:.2f}")

rng = np.random.default_rng(12345)
CL_B = 100.0
CL_IND = 20.0            # post-induction burden
b0 = K * (CL_B - CL_IND) # 0.42 pts/yr with the antibody present


def power(n_per_arm, effect, sd, n_trials=1000, alpha=0.05):
    z = 1.959964
    hits = 0
    for _ in range(n_trials):
        a = rng.normal(0, sd, n_per_arm)
        b = rng.normal(-effect, sd, n_per_arm)
        se = math.sqrt(2 * sd ** 2 / n_per_arm)
        if abs((a.mean() - b.mean()) / se) > z:
            hits += 1
    return hits / n_trials


def effect_state(T_years=2.0):
    """benefit decays only as plaque re-accumulates"""
    return K * RECUM * T_years ** 2 / 2


def effect_occupancy(T_years=2.0, tau_m=3.0):
    """benefit lost with antibody washout, tau in months"""
    reach = T_years * 12 / tau_m
    return b0 * (T_years - tau_m / 12 * (1 - math.exp(-reach)))


print(f"  scenario S (state-carried): effect at 24 mo = {effect_state():.3f} pts")
print(f"  scenario O (washout, 3 mo):  effect at 24 mo = {effect_occupancy():.3f} pts")
for n in [59, 100, 150, 200, 300]:
    print(f"  n={n:>3}/arm: power S = {power(n, effect_state(), sd2):.2f}, power O = {power(n, effect_occupancy(), sd2):.2f}, "
          f"power(0.55/yr class effect) = {power(n, 1.10, sd2):.2f}")

# closed-form n for 80%
for label, eff in [("S", effect_state()), ("O", effect_occupancy()), ("class effect 1.1", 1.10)]:
    n = 2 * ((1.96 + 0.84) * sd2 / eff) ** 2
    print(f"  required n/arm for 80% power, {label}: {math.ceil(n)}")

# ------------------------------------------------------------------ meta-regression
print("\n== D. arm-level meta-regression ==")
arms = pd.DataFrame([
    # name, n, baseline CL, end CL, dCDR-SB, years
    ("TRAILBLAZER-ALZ 2, low/medium tau", 1182, 103.7, 15.7, 0.68, 1.46),
    ("TRAILBLAZER-ALZ 2, all strata", 1736, 103.7, 16.7, 0.70, 1.46),
    ("EMERGE, high dose", 1643, 85.0, 25.0, 0.39, 1.50),
    ("ENGAGE, high dose", 1653, 91.0, 37.0, -0.03, 1.50),
    ("Clarity AD", 1795, 78.0, 23.0, 0.45, 1.50),
    ("GRADUATE I", 984, 92.0, 34.0, 0.31, 2.23),
    ("GRADUATE II", 975, 98.0, 51.0, 0.19, 2.23),
], columns=["arm", "n", "cl_base", "cl_end", "d_cdrsb", "years"])
arms["d_cl"] = arms["cl_base"] - arms["cl_end"]
arms["w"] = arms["n"]


def wls(y, cols, d=arms):
    w = d["n"].values / d["n"].values.mean()
    W = np.diag(w)
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols])
    yy = d[y].values
    beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ yy)
    resid = yy - X @ beta
    ss_res = float((resid ** 2 * w).sum())
    ss_tot = float(((yy - np.average(yy, weights=w)) ** 2 * w).sum())
    return beta, 1 - ss_res / ss_tot, X @ beta


for ycol, cols in [("d_cdrsb", ["d_cl"]), ("d_cdrsb", ["cl_end"]), ("d_cdrsb", ["d_cl", "cl_end"])]:
    beta, r2m, pred = wls(ycol, cols)
    print(f"  {ycol} ~ {' + '.join(cols)}: beta={np.round(beta,4)}, R2(w)={r2m:.3f}")
    print(f"     observed {np.round(arms['d_cdrsb'].values,2)} vs predicted {np.round(pred,2)}")

# quadratic in end-CL burden (does benefit saturate below a burden floor?)
arms["cl_end2"] = arms["cl_end"] ** 2
beta_q, r2_q, _ = wls("d_cdrsb", ["cl_end", "cl_end2"])
print(f"  d_cdrsb ~ cl_end + cl_end^2: beta={np.round(beta_q,5)}, R2(w)={r2_q:.3f}")

# leave-one-arm-out: how much of the fit rests on ENGAGE?
for i, a in arms.iterrows():
    d2 = arms.drop(i)
    b2, r2_2, _ = wls("d_cdrsb", ["cl_end"], d=d2)
    print(f"  drop {a['arm']:<34} beta_endCL={b2[1]:+.4f} R2={r2_2:.3f}")

# rank agreement without scipy
r_end = pd.Series(arms["cl_end"].values).rank().values
r_ben = pd.Series(arms["d_cdrsb"].values).rank().values
rho = float(np.corrcoef(r_end, r_ben)[0, 1])
print(f"  Spearman rho(end CL, benefit) = {rho:.3f} (n = 7 arms)")

# the EMERGE/ENGAGE natural experiment: same molecule, same dose
em, en = arms.iloc[2], arms.iloc[3]
print(f"  EMERGE vs ENGAGE: dCL {em['d_cl']:.0f} vs {en['d_cl']:.0f} (diff {em['d_cl']-en['d_cl']:.0f}), "
      f"end CL {em['cl_end']:.0f} vs {en['cl_end']:.0f} (diff {en['cl_end']-en['cl_end']:.0f}), "
      f"benefit {em['d_cdrsb']:+.2f} vs {en['d_cdrsb']:+.2f}")

arms.to_csv(os.path.join(OUT, "arms.csv"), index=False)
coh[["RID", "cdrsb0", "slope", "CL", "amyloid_pos", "reachable", "share_reachable", "PTAU", "WMH_pct", "DIAG"]].to_csv(
    os.path.join(OUT, "patient_tank.csv"), index=False)
print("\nwritten to", OUT)
