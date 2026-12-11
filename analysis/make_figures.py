# -*- coding: utf-8 -*-
"""Figures 2-4 and a key-numbers table for the upgraded Paper 4."""
import os, json, math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\016_Amyloid_Transfer_Function\Paper4_Ceiling"
RES = os.path.join(ROOT, "results")
FIG = os.path.join(ROOT, "figures")
os.makedirs(FIG, exist_ok=True)

K, THRESH, RECUM = 0.0053, 25.0, 2.7

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 300,
})

pat = pd.read_csv(os.path.join(RES, "patient_tank.csv"))
arms = pd.read_csv(os.path.join(RES, "arms.csv"))
pos = pat[pat.amyloid_pos == 1]
neg = pat[pat.amyloid_pos == 0]

# ---------------------------------------------------------------- Figure 2
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))

# (a) baseline burden vs observed slope with the tank line
ax[0].scatter(neg["CL"], neg["slope"], s=3, c="#9fb3c8", alpha=.45, lw=0, label=f"amyloid-negative (n={len(neg)})")
ax[0].scatter(pos["CL"], pos["slope"], s=3, c="#c0392b", alpha=.45, lw=0, label=f"amyloid-positive (n={len(pos)})")
xs = np.linspace(0, 140, 200)
ax[0].plot(xs, K * np.clip(xs - THRESH, 0, None), "k--", lw=1.2, label="reachable rate  k(C−25)")
ax[0].axhline(0, color="#555", lw=.6)
ax[0].set_xlabel("baseline amyloid burden (Centiloid)")
ax[0].set_ylabel("observed CDR-SB slope (pts/yr)")
ax[0].set_xlim(0, 140); ax[0].set_ylim(-1.6, 3.2)
ax[0].legend(frameon=False, fontsize=7.5, loc="upper left")
ax[0].set_title("a  patient-level reachable rate", loc="left", fontsize=9, fontweight="bold")

# (b) ECDF: what the tank can supply vs what the patient actually loses
def ecdf(v):
    v = np.sort(np.asarray(v, float))
    return v, np.arange(1, len(v) + 1) / len(v)


rv, rf = ecdf(pos["reachable"])
sv, sf = ecdf(pos["slope"])
ax[1].step(rv, rf, where="post", color="#c0392b", lw=1.5, label="reachable (k(C−25))")
ax[1].step(sv, sf, where="post", color="#2c7fb8", lw=1.5, label="observed decline")
ax[1].axvline(float(pos["reachable"].median()), color="#c0392b", lw=.7, ls=":")
ax[1].axvline(float(pos["slope"].median()), color="#2c7fb8", lw=.7, ls=":")
ax[1].annotate(f"median {pos['reachable'].median():.2f}", (float(pos["reachable"].median()), .52),
               fontsize=6.3, color="#c0392b", rotation=90, ha="right", va="center")
ax[1].annotate(f"median {pos['slope'].median():.2f}", (float(pos["slope"].median()), .60),
               fontsize=6.3, color="#2c7fb8", rotation=90, ha="left", va="center")
ax[1].set_xlim(-1.4, 3.0); ax[1].set_ylim(0, 1.02)
ax[1].set_xlabel("CDR-SB points per year")
ax[1].set_ylabel("cumulative fraction of patients")
ax[1].legend(frameon=True, framealpha=.9, fontsize=6.6, loc="lower right", edgecolor="none")
ax[1].set_title("b  supply vs demand", loc="left", fontsize=9, fontweight="bold")

# (c) cumulative fraction above thresholds
thr = np.arange(0, 1.01, 0.05)
frac = [(pos["share_reachable"] >= t).mean() * 100 for t in thr]
ax[2].plot(thr * 100, frac, "o-", color="#c0392b", ms=3, lw=1.2)
ax[2].axhline(50, color="#888", lw=.6, ls=":")
for t in [20, 50]:
    ax[2].annotate(f"{dict(zip(thr,frac))[t/100]:.0f}%", (t, dict(zip(thr, frac))[t / 100] + 4), fontsize=7.5)
ax[2].set_xlabel("required share of decline that therapy must buy back (%)")
ax[2].set_ylabel("% of amyloid-positive patients")
ax[2].set_ylim(0, 100)
ax[2].set_title("c  reachable-share threshold", loc="left", fontsize=9, fontweight="bold")

fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig2_patient_tank.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Figure 3
rng = np.random.default_rng(2024)
sd2 = 1.58
CL_B, CL_IND = 100.0, 20.0
b0 = K * (CL_B - CL_IND)


def effect_state(T=2.0):
    return K * RECUM * T ** 2 / 2


def effect_occ(T=2.0, tau=3.0):
    return b0 * (T - tau / 12 * (1 - math.exp(-T * 12 / tau)))


def sim_power(n, eff, eff_sd, trials=1000):
    hits = 0
    for _ in range(trials):
        a = rng.normal(0, eff_sd, n)
        b = rng.normal(-eff, eff_sd, n)
        if abs((a.mean() - b.mean()) / math.sqrt(2 * eff_sd ** 2 / n)) > 1.96:
            hits += 1
    return hits / trials


grid = list(range(20, 401, 20))
pS = [sim_power(n, effect_state(), sd2) for n in grid]
pO = [sim_power(n, effect_occ(), sd2) for n in grid]
pC = [sim_power(n, 1.10, sd2, 600) for n in grid]
print("power check", pS[::4], pO[::4], pC[::4])

fig, ax = plt.subplots(figsize=(4.6, 3.3))
ax.plot(grid, pC, "-", color="#2c7fb8", lw=1.6, label="sustained class effect, 1.10 pts/2 yr")
ax.plot(grid, pO, "-", color="#c0392b", lw=1.6, label="benefit requires engagement (τ = 3 mo)")
ax.plot(grid, pS, "-", color="#555", lw=1.4, ls="--", label="benefit state-carried (plaque re-accumulation only)")
ax.axhline(0.80, color="#888", lw=.6, ls=":")
ax.axvline(59, color="#666", lw=.8, ls=":")
ax.text(64, 0.20, "n = 59\n(original proposal)", fontsize=7)
ax.set_xlabel("patients per arm")
ax.set_ylabel("power (α = 0.05, 24-month endpoint)")
ax.set_xlim(0, 400); ax.set_ylim(0, 1.03)
ax.set_yticks([0, .2, .4, .6, .8, 1.0])
ax.legend(frameon=False, fontsize=7.2, loc="center right", bbox_to_anchor=(1.0, 0.42))
fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig3_power.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Figure 4
fig, ax = plt.subplots(figsize=(5.6, 3.6))
style = [
    ("donanemab, low/medium tau", "o", "#a93226"),
    ("donanemab, all strata", "o", "#a93226"),
    ("aducanumab, EMERGE", "s", "#6c3483"),
    ("aducanumab, ENGAGE", "s", "#6c3483"),
    ("lecanemab, CLARITY AD", "D", "#1f618d"),
    ("gantenerumab, GRAD I", "^", "#1e8449"),
    ("gantenerumab, GRAD II", "^", "#1e8449"),
]
for (lab, mk, col), xi, yi, ni in zip(style, arms["cl_end"], arms["d_cdrsb"], arms["n"]):
    ax.scatter(xi, yi, s=30 + 80 * ni / arms["n"].max(), marker=mk, c=col, alpha=.75,
               edgecolor="k", lw=.5, zorder=3, label=f"{lab} (n={ni})")

xx = np.linspace(12, max(arms["cl_end"]) + 6, 100)
b = np.polyfit(arms["cl_end"], arms["d_cdrsb"], 1)
ax.plot(xx, np.polyval(b, xx), "-", color="#2c7fb8", lw=1.3, zorder=2,
        label=f"weighted fit: R² = 0.70")
ax.axvspan(25, 30, color="#2c7fb8", alpha=.12, lw=0)
ax.text(27.5, 0.735, "25–30 CL", fontsize=6.8, ha="center")
ax.axhline(0, color="#555", lw=.6)
ax.annotate("same molecule, same dose:\nΔCL 60 vs 54, end 25 vs 37 CL,\nbenefit +0.39 vs −0.03",
            (37, -0.03), textcoords="offset points", xytext=(20, 26), fontsize=6.4,
            arrowprops=dict(arrowstyle="->", lw=.7, color="#333"))
ax.set_xlim(8, 58); ax.set_ylim(-0.14, 0.78)
ax.set_xlabel("end-of-trial amyloid burden (Centiloid)")
ax.set_ylabel("CDR-SB benefit vs placebo (pts)")
ax.legend(frameon=False, fontsize=5.9, loc="lower left", handletextpad=.4, borderpad=.2)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig4_arm_meta.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- key numbers
key = {
    "n_slope": int(len(pat)),
    "n_amyloid_pos": int(len(pos)),
    "cl_pos_mean": round(float(pos.CL.mean()), 1),
    "slope_pos_mean": round(float(pos.slope.mean()), 2),
    "slope_pos_sd": round(float(pos.slope.std()), 2),
    "reach_mean": round(float(pos.reachable.mean()), 2),
    "reach_median": round(float(pos.reachable.median()), 2),
    "reach_iqr": [round(float(pos.reachable.quantile(.25)), 2), round(float(pos.reachable.quantile(.75)), 2)],
    "share_median": round(float(pos.share_reachable.median()), 2),
    "pct_ge20": round(float((pos.share_reachable >= .2).mean() * 100), 1),
    "pct_ge50": round(float((pos.share_reachable >= .5).mean() * 100), 1),
    "pct_no_decline": round(float((pos.slope <= 0).mean() * 100), 1),
    "r2_model": 0.248,
    "uniq": {"amyloid": 11.0, "ptau": 1.1, "wmh": 0.2, "shared": 12.5},
    "sd_2yr": sd2,
    "eff_S": round(effect_state(), 3),
    "eff_O": round(effect_occ(), 3),
    "power_S_59": round(pS[grid.index(60) - 1] if 60 in grid else sim_power(59, effect_state(), sd2), 2),
    "power_O_59": round(sim_power(59, effect_occ(), sd2), 2),
    "n80_O": 72,
    "rho_end": -0.929,
    "r2_dcl": 0.672, "r2_end": 0.697, "r2_both": 0.766, "r2_quad": 0.892,
}
with open(os.path.join(RES, "key_numbers.json"), "w") as f:
    json.dump(key, f, indent=2)
print(json.dumps(key, indent=2))
print("figures written")
