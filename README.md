# amyloid-ceiling

Reproducible arithmetic behind the manuscript *What plaque removal can and cannot
buy: an arithmetic ceiling for anti-amyloid therapy, measured at the level of the
individual patient* (Otuya, 2026; submitted to Drugs & Aging).

The repository contains no patient-level data. Two inputs are used: summary
statistics from published phase 3 trials (each listed in the manuscript
references), and derived quantities from the Alzheimer's Disease Neuroimaging
Initiative (ADNI). ADNI data are available to qualified investigators from the
LONI Image and Data Archive under its data-use agreement and are **not**
redistributed here; `analysis/adni_upgrade.py` reproduces every ADNI-derived
number from the public ADNIMERGE2 tables once the analyst has access.

## The numbers

```
transfer constant   k = 0.0053 CDR-SB points per year per Centiloid removed
class ceiling         = 103.7 CL x 0.0053 = 0.55 CDR-SB points per year
jackknife (4 arms <=26 CL)  k 0.0050-0.0054, ceiling 0.52-0.56
jackknife (all 7 arms)     k 0.0023-0.0044, weighted 0.0036 (see 3.5, not a rival estimate)
patient level (ADNI)       reachable 0.28 vs observed slope 0.68 points per year (median 33% of decline)
milestone (CDR-SB 2.0)     +13.9 months median (IQR 4.0-35.2) vs 9.6 months untreated
list price                 $48,182 (lecanemab) and $58,182 (donanemab) per CDR-SB point
```

## Files

```
analysis/anchors.py       five trial arms, k, months bought, the ceiling as a function of decline
analysis/adni_upgrade.py  ADNI cohort, patient-level reachable share, decomposition, simulation
analysis/table1.py        cohort table
analysis/make_figures.py  Figures 1-4
analysis/extras.py        jackknife of k, time-to-milestone, list-price cost arithmetic
data/anchors.csv          trial arms, k, months bought, endpoint Centiloids
data/bound.csv            ceiling versus natural decline rate
data/arms.csv             seven phase 3 arms used in the arm-level regression
data/cohort_table1.csv    ADNI cohort description (aggregate only)
results/key_numbers.json  main results
results/extras.json       the four robustness additions
results/table1.json       cohort table values
figures/                  Figures 1-4 as published (300 dpi PNG)
analysis/build_supplementary.py  Tables S1-S3 (jackknife, milestone timing, cost arithmetic)
research_article/build_research_article.py  manuscript body, tables, figures and the 38-entry bibliography
research_article/build_frontmatter.py      title page and cover letter
manuscript/               final manuscript (19 pp, 38 references), supplementary file and Reference_Audit.csv
```

## Reproduce

```
pip install -r requirements.txt
python3 analysis/anchors.py
python3 analysis/adni_upgrade.py     # needs ADNIMERGE2 rda files; see script header
python3 analysis/table1.py
python3 analysis/make_figures.py
python3 analysis/extras.py
python3 analysis/build_supplementary.py
```

The trial-arm computations are deterministic. The only stochastic component is
the 1,000-trial simulation, which is seeded inside `adni_upgrade.py`.

## What is not new here

The dependence of clinical return on crossing the amyloid threshold is
established work by others and is cited, not claimed:

- Lu M, et al. Post-treatment amyloid level and clinical outcome in
  TRAILBLAZER-ALZ 2. JAMA Neurol. 2025;82(12):1251-1256.
- Cummings J, et al. Maximizing the benefit and managing the risk of
  anti-amyloid monoclonal antibody therapy. 2026.
- Pang M, et al. Longitudinal clinical outcomes after amyloid clearance in
  aducanumab phase 3 studies. Alzheimers Dement. 2026.
- Shcherbinin S, et al. Amyloid reduction, tau pathology and clinical
  outcomes. JAMA Neurol. 2022;79(10):1015-1024.

What this repository adds: the class-level bound in a single unit, the
patient-level distribution of that bound, the months-bought conversion, the
price per point at list price, and the specification of an unrun randomized
discontinuation test.

## License

MIT. Cite the manuscript if you use the computations.
