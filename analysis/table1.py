# -*- coding: utf-8 -*-
"""Table 1 for the research article: cohort description by amyloid status."""
import os, json
import numpy as np, pandas as pd, rdata

BASE = r"C:\Users\otuya\Downloads\Compressed\ADNIMERGE2\ADNIMERGE2\data"
ROOT = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\016_Amyloid_Transfer_Function\Paper4_Ceiling"
OUT = os.path.join(ROOT, "results")


def load(n):
    c = rdata.conversion.convert(rdata.parser.parse_file(os.path.join(BASE, n + ".rda")))
    d = c[list(c.keys())[0]]
    return (d.copy() if isinstance(d, pd.DataFrame) else pd.DataFrame(d))


def dtc(col):
    v = pd.to_numeric(col, errors="coerce")
    if v.notna().mean() > .9:
        return pd.Timestamp("1970-01-01") + pd.to_timedelta(v, unit="D")
    return pd.to_datetime(col, errors="coerce", format="mixed")


cdr = load("CDR"); cdr["RID"] = pd.to_numeric(cdr.RID, errors="coerce")
cdr["CDRSB"] = pd.to_numeric(cdr.CDRSB, errors="coerce"); cdr["date"] = dtc(cdr.VISDATE)
cdr = cdr.dropna(subset=["RID", "CDRSB", "date"]).drop_duplicates(["RID", "date"]).sort_values(["RID", "date"])

demo = load("PTDEMOG"); demo["RID"] = pd.to_numeric(demo.RID, errors="coerce")
demo["DOB"] = pd.to_datetime(pd.to_numeric(demo.PTDOBYY, errors="coerce").round().astype("Int64").astype(str) + "-07-01", errors="coerce")
sexcol = [c for c in demo.columns if c.upper().startswith("PTGENDER")]
demo["SEX"] = demo[sexcol[0]] if sexcol else np.nan
demo = demo.dropna(subset=["RID"]).drop_duplicates("RID")

rows = []
for rid, g in cdr.groupby("RID"):
    if len(g) < 3: continue
    t = (g.date - g.date.iloc[0]).dt.days.values / 365.25
    if t.max() < 1.5: continue
    s = np.polyfit(t, g.CDRSB.values, 1)[0]
    rows.append(dict(RID=rid, cdrsb0=float(g.CDRSB.iloc[0]), slope=float(s),
                     nvis=len(g), span=float(t.max()), t0=g.date.iloc[0]))
sub = pd.DataFrame(rows)

pat = pd.read_csv(os.path.join(OUT, "patient_tank.csv"))
sub = sub.merge(pat[["RID", "CL", "amyloid_pos", "PTAU", "WMH_pct", "DIAG", "reachable"]], on="RID", how="inner")
sub = sub.merge(demo[["RID", "DOB", "SEX"]], on="RID", how="left")
sub["AGE"] = (sub.t0 - sub.DOB).dt.days / 365.25
sub["SEX"] = sub["SEX"].astype("string").str[0].str.upper()

def med(s): return f"{s.median():.2f} ({s.quantile(.25):.2f}-{s.quantile(.75):.2f})"

t1 = {}
for lab, g in [("all", sub), ("pos", sub[sub.amyloid_pos == 1]), ("neg", sub[sub.amyloid_pos == 0])]:
    t1[lab] = dict(
        n=len(g), visits=f"{g.nvis.median():.0f} ({g.nvis.quantile(.25):.0f}-{g.nvis.quantile(.75):.0f})",
        fu=f"{g.span.median():.1f} ({g.span.quantile(.25):.1f}-{g.span.quantile(.75):.1f})",
        age=f"{g.AGE.mean():.1f} ± {g.AGE.std():.1f}",
        female=f"{100*(g.SEX=='F').mean():.0f}%",
        cdrsb0=med(g.cdrsb0), cl=med(g.CL), ptau=med(g.PTAU.dropna()), wmh=med(g.WMH_pct.dropna()),
        mci=f"{100*(g.DIAG=='MCI').mean():.0f}%", dem=f"{100*(g.DIAG=='Dementia').mean():.0f}%",
        slope=med(g.slope), reach=med(g.reachable),
    )
print(json.dumps(t1, indent=2))
json.dump(t1, open(os.path.join(OUT, "table1.json"), "w"), indent=2)
sub.to_csv(os.path.join(OUT, "cohort_table1.csv"), index=False)
print("n with age:", sub.AGE.notna().sum())
