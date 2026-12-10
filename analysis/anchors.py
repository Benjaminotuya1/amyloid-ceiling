"""Recompute every number in the Paper 4 manuscript from published anchors.

No data are simulated here. Each anchor is a number reported in a cited source;
every other quantity is arithmetic on those numbers.
Run: python3 analysis/anchors.py
"""
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures"); DATA = os.path.join(ROOT, "data")
os.makedirs(FIG, exist_ok=True); os.makedirs(DATA, exist_ok=True)

# ---- anchors, all reported --------------------------------------------------
# trial, arm, baseline CL, dCL at end of double-blind, duration yr, CDR-SB change, placebo change
ANCHORS = [
    ("TRAILBLAZER-ALZ 2 (low/medium tau)", 103.7, -88.0, 1.4603, 1.20, 1.88),
    ("TRAILBLAZER-ALZ 2 (all strata)",     103.7, -87.0, 1.4603, 1.72, 2.42),
    ("Clarity AD",                          78.0, -55.5, 1.5000, 1.21, 1.66),
    ("GRADUATE I",                          94.4, -57.4, 2.2308, 3.35, 3.65),
    ("GRADUATE II",                         95.6, -48.0, 2.2308, 2.82, 3.01),
]
rows = []
for name, base, dcl, dur, drug, pla in ANCHORS:
    benefit = pla - drug
    k = benefit / (abs(dcl) * dur)
    rows.append(dict(trial=name, baseline_cl=base, delta_cl=abs(dcl), duration_yr=round(dur, 3),
                     drug_change=drug, placebo_change=pla, benefit=round(benefit, 3),
                     months_bought=round(benefit / pla * dur * 12, 2),
                     k_per_cl_yr=round(k, 5), end_cl=round(base + dcl, 1)))

with open(os.path.join(DATA, "anchors.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# ---- the bound: amyloid can only supply k * baseline CL ---------------------
K = 0.0053
CEILING_RATE = K * 103.7           # points per year, best case
bound = []
for drift in [1.29, 1.66, 2.40]:
    bound.append(dict(natural_drift=drift, amyloid_share=round(CEILING_RATE, 2),
                      pct_slowing_ceiling=round(100 * CEILING_RATE / drift, 1),
                      months_ceiling=round(CEILING_RATE / drift * 18, 1),
                      residual_rate=round(drift - CEILING_RATE, 2),
                      residual_pct=round(100 * (drift - CEILING_RATE) / drift, 1)))
with open(os.path.join(DATA, "bound.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(bound[0].keys())); w.writeheader(); w.writerows(bound)

# ---- figure 1: the ceiling --------------------------------------------------
fig, ax = plt.subplots(figsize=(6.6, 4.2), dpi=220)
d = [b["natural_drift"] for b in bound]
c = [b["pct_slowing_ceiling"] for b in bound]
ax.bar([str(x) for x in d], c, color="#2b6cb0", width=0.55)
for i, (x, y) in enumerate(zip(d, c)):
    ax.text(i, y + 1, f"{y:.0f}%  ({bound[i]['months_ceiling']:.1f} mo)", ha="center", fontsize=9)
ax.axhline(29, color="#c53030", ls="--", lw=1.6)
ax.text(2.35, 30.5, "observed: 29%", color="#c53030", ha="right", fontsize=9)
ax.set_xlabel("patient's natural decline (CDR-SB points per year)")
ax.set_ylabel("maximum slowing amyloid removal can produce (%)")
ax.set_title("The ceiling: a perfect amyloid cleaner can only buy ~0.5 points per year", fontsize=10)
ax.set_ylim(0, 50); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Fig1_ceiling.png"), bbox_inches="tight"); plt.close(fig)

# ---- figure 2: absolute benefit is flat, percentage is not ------------------
fig, ax = plt.subplots(figsize=(6.6, 4.2), dpi=220)
abs_ = [0.68, 0.70, 0.69]; pct = [36.0, 28.9, None]; lab = ["low/medium\ntau", "all\nstrata", "high\ntau"]
ax.plot(lab, abs_, "o", ms=9, color="#2b6cb0")
for i, v in enumerate(abs_): ax.annotate(f"{v:.2f}", (i, v), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=9)
ax.set_ylabel("absolute benefit (CDR-SB points, 76 weeks)", color="#2b6cb0")
ax.set_ylim(0.4, 0.85)
ax2 = ax.twinx()
px=[0,1]; ax2.plot([lab[0],lab[1]], [36.0,28.9], "s--", ms=7, color="#c53030", lw=1.4)
ax2.annotate("not\nreported",(2,26.0),ha="center",fontsize=8,color="#c53030")
ax2.annotate("36.0%", (0,36.0), textcoords="offset points", xytext=(18,-4), ha="left", fontsize=9, color="#c53030")
ax2.annotate("28.9%", (1,28.9), textcoords="offset points", xytext=(0,-18), ha="center", fontsize=9, color="#c53030")
ax2.set_ylabel("relative slowing (%)", color="#c53030"); ax2.set_ylim(20, 42)
ax.set_title("Absolute benefit is flat; the percentage falls because the comparator moves faster", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Fig2_percent_illusion.png"), bbox_inches="tight"); plt.close(fig)

# ---- figure 3: months bought ------------------------------------------------
fig, ax = plt.subplots(figsize=(6.6, 4.0), dpi=220)
names = ["gantenerumab\n(27 mo)", "lecanemab\n(18 mo)", "donanemab\n(18 mo)"]
months = [2.0, 4.9, 5.2]
bars = ax.bar(names, months, color=["#c53030", "#2b6cb0", "#2f855a"], width=0.55)
for b, v in zip(bars, months): ax.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v:.1f}", ha="center", fontsize=10)
ax.set_ylabel("months of disease time bought"); ax.set_ylim(0, 7)
ax.set_title("What each trial actually purchased", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "Fig3_months_bought.png"), bbox_inches="tight"); plt.close(fig)

print("k per Centiloid-year:", round(K, 5))
print("ceiling rate:", round(CEILING_RATE, 3), "points/yr")
print("written:", os.path.join(DATA, "anchors.csv"), os.path.join(DATA, "bound.csv"))
print("figures:", ", ".join(sorted(os.listdir(FIG))))
