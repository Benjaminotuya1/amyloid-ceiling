# amyloid-ceiling

Reproducible arithmetic behind the manuscript *Anti-amyloid therapy is near its
arithmetic ceiling: a quantitative bound of 0.55 CDR-SB points per year, and the
randomized discontinuation test that remains* (Otuya, 2026).

The repository contains no patient data. Every quantity is computed from
summary statistics reported in published trials, each of which is listed with
its source in the manuscript reference list.

## The two numbers

```
transfer value   k = 0.0053 CDR-SB points per year per Centiloid removed
class ceiling      = 103.7 CL x 0.0053 = 0.55 CDR-SB points per year
```

`k` is a descriptive ratio: between-arm CDR-SB difference divided by the
Centiloids removed in the treated arm divided by the double-blind duration. It
is not a fitted parameter.

## Files

```
analysis/anchors.py        computes data/anchors.csv, data/bound.csv and the three figures
data/anchors.csv           five trial arms, k, months bought, endpoint Centiloids
data/bound.csv             the ceiling as a function of the patient's decline rate
figures/Fig1_ceiling.png   maximum slowing attributable to amyloid removal
figures/Fig2_percent_illusion.png  absolute benefit is flat while the percentage falls
figures/Fig3_months_bought.png     months of disease time purchased by each programme
```

## Reproduce

```
pip install -r requirements.txt
python3 analysis/anchors.py
```

Outputs are deterministic. No random seed is used because nothing is simulated.

## What is not new here

The dependence of clinical return on crossing the amyloid threshold is
established work by others and is cited, not claimed:

- Cummings J, et al. *Maximizing the benefit and managing the risk of
  anti-amyloid monoclonal antibody therapy.* 2026.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC12047478/
- Pang Y, et al. *Longitudinal clinical outcomes after amyloid clearance in
  aducanumab phase 3 studies.* Alzheimers Dement, 7 October 2026.
  https://doi.org/10.1002/alz.71758

What the repository adds: the class-level bound in a single unit, the
months-bought conversion for all three programmes, and the specification of an
unrun randomized test.

## License

MIT. Cite the manuscript if you use the computations.
