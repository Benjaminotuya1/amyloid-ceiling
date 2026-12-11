# -*- coding: utf-8 -*-
"""Build the supplementary file for Paper 4: three tables behind the four additions."""
import json, os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "manuscript", "Submission_Package")
art = pd.read_csv(os.path.join(ROOT, "results", "arms.csv"))
art["k"] = art.d_cdrsb / (art.d_cl * art.years)
ex = json.load(open(os.path.join(ROOT, "results", "extras.json")))

doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.3); sec.right_margin = Cm(2.3)
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)


def para(text, size=10.5, bold=False, italic=False, after=6, align="just"):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if align == "just" else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(after)
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    return p


para("Supplementary Material", size=14, bold=True, after=2, align="left")
para("What plaque removal can and cannot buy: an arithmetic ceiling for anti-amyloid therapy, "
     "measured at the level of the individual patient", size=11, italic=True, after=2, align="left")
para("Benjamin Goodluck Otuya, MSc", size=10, after=12, align="left")
para("This file carries the arithmetic behind the four robustness additions in the main text, and Tables S1-S3 "
     "are cited at the points where their results are used. Every number here is produced by analysis/extras.py in the "
     "deposited repository (github.com/Benjaminotuya1/amyloid-ceiling), which also carries the arm-level inputs and the "
     "resulting json; Tables S2 and S3 use ADNI-derived slopes that the data-use agreement does not permit redistributing, "
     "but an investigator with data access can regenerate them from the deposited script.", after=12)


def table(caption, header, rows, widths=None, note=None):
    para(caption, size=10, bold=True, after=3, align="left")
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
        hdr[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(9)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER if i else WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    if note:
        para(note, size=8.5, italic=True, after=14, align="left")
    else:
        para("", size=6, after=8)


# ---------------------------------------------------------------- Table S1
low = art[art.cl_end <= 26].reset_index(drop=True)
rows = []
for i in range(len(low)):
    d = low.drop(low.index[i])
    k2 = (d.k * d.n).sum() / d.n.sum()
    rows.append([low.arm[i], "%d" % low.n[i], "%.4f" % low.k[i], "%.6f" % k2, "%.2f" % (103.7 * k2)])
rows.append(["All four arms, no omission", "%d" % low.n.sum(),
             "%.6f (weighted)" % ex["k_weighted_low"], "%.6f" % ex["k_weighted_low"],
             "%.2f" % ex["ceiling_low"]])
rows.append(["All seven arms, no omission", "%d" % art.n.sum(),
             "%.6f (weighted)" % ex["k_weighted_all"], "%.6f" % ex["k_weighted_all"],
             "%.2f" % ex["ceiling_all"]])
table("Table S1. Leave-one-arm-out sensitivity of the transfer constant k and the derived ceiling.",
      ["Arm omitted", "n", "k of that arm", "k recomputed", "Ceiling (103.7 x k)"],
      rows, widths=[6.4, 1.6, 2.6, 2.6, 3.2],
      note="k = CDR-SB difference divided by Centiloids removed divided by trial duration, in points per year per "
           "Centiloid. The first four rows omit one of the four arms that cleared to 26 CL or below; the last two rows "
           "show the weighted values over four arms and over all seven. Including the three higher-residual arms lowers k "
           "because benefit per CL removed itself falls as clearance stops higher (main text section 3.5), not because the "
           "constant is different.")

# ---------------------------------------------------------------- Table S2
rows = [
    ["Amyloid-positive, baseline CDR-SB < 2.0, slope > 0", "%d" % ex["n_milestone"]],
    ["Own decline above the ceiling (0.55 points per year)", "%d" % ex["n_above_ceiling"]],
    ["Own decline at or below the ceiling", "%d" % ex["n_at_or_below"]],
    ["Median months to CDR-SB 2.0, untreated (IQR)", "%.1f (%.1f-%.1f)" % (ex["untreated_median"], *ex["untreated_iqr"])],
    ["Median months to CDR-SB 2.0, full ceiling applied (IQR)",
     "%.1f (%.1f-%.1f)" % (ex["treated_median"], *ex["treated_iqr"])],
    ["Median delay, months (IQR)", "%.1f (%.1f-%.1f)" % (ex["delay_median"], *ex["delay_iqr"])],
    ["Proportion in whom the milestone is never reached under treatment", "%.1f%%" % ex["pct_never"]],
]
table("Table S2. Time from baseline to CDR-SB 2.0, untreated versus treated at the full ceiling.",
      ["Quantity", "Value"], rows, widths=[11.0, 5.4],
      note="Computed from baseline CDR-SB and the individual slope, assuming linear change. Treated time uses "
           "(2.0 - baseline) / ((slope - 0.55) / 12); participants whose slope is at or below 0.55 have no finite treated "
           "time, and they are counted as never reaching the milestone rather than as delayed. Interval estimates are "
           "quartiles across participants, not confidence intervals.")

# ---------------------------------------------------------------- Table S3
rows = [
    ["Lecanemab, annual list price", "$26,500"],
    ["Donanemab, annual list price", "$32,000"],
    ["Ceiling applied (points per year)", "0.55"],
    ["Cost per CDR-SB point, lecanemab", "$%s" % format(int(ex["cost_per_point"]["lecanemab"]), ",")],
    ["Cost per CDR-SB point, donanemab", "$%s" % format(int(ex["cost_per_point"]["donanemab"]), ",")],
    ["Months of decline postponed over 18 months (low / middle / high decline rate)", "7.7 / 6.0 / 4.1"],
    ["Lecanemab, cost per month postponed", "$5,162 / $6,625 / $9,695"],
    ["Donanemab, cost per month postponed", "$6,234 / $8,000 / $11,707"],
]
table("Table S3. List-price cost arithmetic for one CDR-SB point and for one month of decline postponed.",
      ["Quantity", "Value"], rows, widths=[11.0, 5.4],
      note="Annual list prices for a year of therapy at the labelled maintenance dose, divided by the ceiling in points "
           "per year, and by the months of decline postponed over an 18-month course. Administration, amyloid PET, the "
           "MRI schedule required for ARIA surveillance, infusion costs and rebates are excluded, and no discounting or "
           "quality-of-life weighting is applied. These are arithmetic ratios, not a cost-effectiveness analysis: no "
           "incremental cost-effectiveness ratio and no willingness-to-pay threshold is implied.")

doc.save(os.path.join(PKG, "07_Supplementary_Tables.docx"))
doc.save(os.path.join(ROOT, "research_article", "Paper4_Supplementary_Tables.docx"))
print("saved supplementary docx")
