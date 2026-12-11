import pandas as pd, numpy as np, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arms = pd.read_csv(os.path.join(ROOT, "results", "arms.csv"))
arms["k"] = arms.d_cdrsb / (arms.d_cl * arms.years)
print(arms[["arm", "d_cdrsb", "d_cl", "years", "cl_end", "k", "n"]].to_string(index=False))


def wmean(df):
    return float((df.k * df.n).sum() / df.n.sum())


def loo(df):
    return [wmean(df.drop(df.index[i])) for i in range(len(df))]


# primary estimate: the four arms that cleared to 26 CL or below
low = arms[arms.cl_end <= 26].reset_index(drop=True)
k_low = wmean(low)
loo_low = loo(low)
# secondary: all seven arms, which is the restatement of section 3.5 rather than a rival estimate
k_all = wmean(arms)
loo_all = loo(arms)

print("low-burden arms: k", round(k_low, 4), "ceiling", round(103.7 * k_low, 2))
print("  LOO k", [round(x, 4) for x in loo_low],
      "range", round(min(loo_low), 4), round(max(loo_low), 4),
      "ceiling range", round(103.7 * min(loo_low), 2), round(103.7 * max(loo_low), 2))
print("all seven arms: k", round(k_all, 4), "ceiling", round(103.7 * k_all, 2))
print("  LOO k range", round(min(loo_all), 4), round(max(loo_all), 4))

# time to CDR-SB 2.0, treated at the ceiling versus untreated
pt = pd.read_csv(os.path.join(ROOT, "results", "patient_tank.csv"))
p = pt[(pt.amyloid_pos == 1) & (pt.cdrsb0 < 2.0) & (pt.slope > 0)].copy()
p["m_untx"] = (2.0 - p.cdrsb0) / (p.slope / 12)
p["m_tr"] = np.where(p.slope > 0.55, (2.0 - p.cdrsb0) / ((p.slope - 0.55) / 12), np.inf)
p["delay"] = p.m_tr - p.m_untx
fin = p[np.isfinite(p.delay)]
never = int(np.isinf(p.delay).sum())
print("milestone: n", len(p), "above ceiling", len(fin), "at or below", never,
      "median delay", round(fin.delay.median(), 1),
      "IQR", np.round(fin.delay.quantile([.25, .75]).values, 1),
      "untreated median", round(fin.m_untx.median(), 1),
      "IQR", np.round(fin.m_untx.quantile([.25, .75]).values, 1))

# list-price cost arithmetic
LEK, DON = 26500, 32000
months = [7.7, 6.0, 4.1]
out = dict(
    k_weighted_low=round(k_low, 6),
    k_loo_low_min=round(min(loo_low), 6),
    k_loo_low_max=round(max(loo_low), 6),
    k_loo_low=[round(x, 6) for x in loo_low],
    ceiling_low=round(103.7 * k_low, 3),
    ceiling_low_lo=round(103.7 * min(loo_low), 3),
    ceiling_low_hi=round(103.7 * max(loo_low), 3),
    k_weighted_all=round(k_all, 6),
    k_loo_all_min=round(min(loo_all), 6),
    k_loo_all_max=round(max(loo_all), 6),
    ceiling_all=round(103.7 * k_all, 3),
    n_milestone=int(len(p)),
    n_above_ceiling=int(len(fin)),
    n_at_or_below=int(never),
    delay_median=round(float(fin.delay.median()), 2),
    delay_iqr=[round(float(fin.delay.quantile(.25)), 2), round(float(fin.delay.quantile(.75)), 2)],
    untreated_median=round(float(fin.m_untx.median()), 2),
    untreated_iqr=[round(float(fin.m_untx.quantile(.25)), 2), round(float(fin.m_untx.quantile(.75)), 2)],
    treated_median=round(float(fin.m_tr.median()), 2),
    treated_iqr=[round(float(fin.m_tr.quantile(.25)), 2), round(float(fin.m_tr.quantile(.75)), 2)],
    pct_never=round(100 * never / len(p), 1),
    cost_per_point={"lecanemab": round(LEK / 0.55, 0), "donanemab": round(DON / 0.55, 0)},
    cost_per_month={"lecanemab": [round(LEK * 1.5 / m, 0) for m in months],
                    "donanemab": [round(DON * 1.5 / m, 0) for m in months]},
)
json.dump(out, open(os.path.join(ROOT, "results", "extras.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
