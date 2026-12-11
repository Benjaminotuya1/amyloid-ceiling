# -*- coding: utf-8 -*-
"""Regenerate the submission-package front matter for a full Original Research Article (Drugs & Aging)."""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

PKG = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\016_Amyloid_Transfer_Function\Paper4_Ceiling\manuscript\Submission_Package"
TITLE = ("What plaque removal can and cannot buy: an arithmetic ceiling for anti-amyloid therapy, "
         "measured at the level of the individual patient")
JOURNAL = "Drugs & Aging"
TYPE = "Original Research Article"


def newdoc():
    d = Document()
    s = d.sections[0]
    s.top_margin = Cm(2.4); s.bottom_margin = Cm(2.4)
    s.left_margin = Cm(2.5); s.right_margin = Cm(2.5)
    st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
    st.paragraph_format.line_spacing = 1.5; st.paragraph_format.space_after = Pt(6)
    return d


def p(d, text, size=11, bold=False, italic=False, align="left", after=6, before=0):
    par = d.add_paragraph()
    par.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "just": WD_ALIGN_PARAGRAPH.JUSTIFY,
                     "center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]
    par.paragraph_format.space_after = Pt(after); par.paragraph_format.space_before = Pt(before)
    r = par.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
    return par


# ---------------------------------------------------------------- title page
d = newdoc()
p(d, f"Journal: {JOURNAL}", size=10, italic=True)
p(d, f"Article type: {TYPE}", size=10, italic=True, after=18)
p(d, TITLE, size=15, bold=True, after=14)
p(d, "Benjamin Goodluck Otuya, MSc", size=11, bold=True, after=2)
p(d, "Ahmadu Bello University, Zaria, Kaduna State, Nigeria", size=10, italic=True, after=2)
p(d, "ORCID: 0009-0005-9583-6728", size=10, after=2)
p(d, "Corresponding author: Benjamin Goodluck Otuya, otuyabenjamin2000@gmail.com", size=10, after=16)
p(d, "Running title: The amyloid ceiling, quantified per patient", size=10, italic=True, after=4)
p(d, "Keywords: Alzheimer's disease; amyloid; Centiloid; CDR-SB; donanemab; lecanemab; trial design; "
     "treatment discontinuation; pharmacoeconomics", size=10, after=16)
p(d, "Article metrics", size=11, bold=True, after=4)
for line in ["Main text: 5,465 words (Introduction to Conclusion, excluding abstract, references, tables and legends)",
             "Abstract: 384 words, structured (Background, Objective, Methods, Results, Conclusions)",
             "Tables: 5 (Tables 1-5, all cited in order in the text)",
             "Figures: 4 (Figures 1-4, all cited in order in the text)",
             "References: 38, numbered in order of first citation",
             "Supplementary material: 1 file (07_Supplementary_Tables, Tables S1-S3: jackknife of k, milestone timing, cost arithmetic)"]:
    p(d, line, size=10, after=3)
p(d, "Statistics summary", size=11, bold=True, before=12, after=4)
for line in ["Design: secondary analysis of an observational cohort (ADNI) with an embedded Monte Carlo trial simulation "
             "and an arm-level weighted regression of published phase 3 trial results.",
             "Primary quantity: the transfer constant k (CDR-SB points per year per Centiloid removed) and the derived ceiling.",
             "Sensitivity: leave-one-arm-out jackknife of k across the four low-burden arms "
             "(0.0050–0.0054, ceiling 0.52–0.56 points per year).",
             "Software: Python 3.11 (numpy, pandas, rdata, matplotlib)."]:
    p(d, line, size=10, after=3)
import time
for _ in range(6):
    try:
        d.save(os.path.join(PKG, "02_Title_Page.docx")); break
    except PermissionError:
        time.sleep(5)
else:
    d.save(os.path.join(os.environ.get("TEMP", PKG), "02_Title_Page.docx")); print("title page written to TEMP (locked)")

# ---------------------------------------------------------------- cover letter
d = newdoc()
p(d, "11 December 2026", size=10.5, after=10)
p(d, f"The Editor-in-Chief\n{JOURNAL}", size=10.5, after=12)
p(d, f"Re: submission of an {TYPE} — \u201cWhat plaque removal can and cannot buy\u201d", size=11, bold=True, after=10)

paras = [
f"Dear Editor,",
f"I am submitting an Original Research Article for consideration in {JOURNAL}. The manuscript asks a question that the "
"current trial literature answers only implicitly: how many CDR-SB points can the removal of a fixed stock of amyloid "
"plaques buy, and how much of an individual patient's decline does that reach?",
"The paper has three parts. First, it converts the phase 3 results of donanemab, lecanemab and aducanumab into a single "
"transfer constant, 0.0053 CDR-SB points per year per Centiloid removed, from which a ceiling of about 0.55 points per "
"year follows for a patient entering with 100 Centiloid. Against natural declines of 1.29, 1.66 and 2.40 points per year, "
"that ceiling is 42.6%, 33.1% and 22.9% slowing, or 7.7, 6.0 and 4.1 months over an 18-month trial. Second, it takes the "
"ceiling down to individuals in ADNI: in 448 amyloid-positive participants with individually estimated slopes, the "
"amyloid-reachable rate is 0.28 points per year against an observed decline of 0.68, a median of 33% of the patient's own "
"decline; one participant in four has no decline to buy back. Third, it replaces an assumed power calculation with an "
"empirical one, simulating a post-clearance discontinuation trial 1,000 times using the observed variance of ADNI slopes, "
"and shows that the design can discriminate between a plaque-state mechanism and a drug-engagement mechanism at roughly "
"75 evaluable participants per arm.",
"Three checks make the arithmetic testable rather than asserted. A leave-one-arm-out jackknife across the four "
"arms that cleared to 26 Centiloid or below moves the transfer constant between 0.0050 and 0.0054, so the ceiling is an "
"interval of 0.52 to 0.56 points per year rather than a point estimate. A milestone analysis that avoids the linear-slope "
"assumption shows CDR-SB 2.0 postponed by a median 13.9 months among patients declining faster than the ceiling. And the "
"ceiling is priced: at US list prices a CDR-SB point costs roughly $48,000 to $58,000, or $5,200 to $11,700 per month of "
"decline postponed over an 18-month course. Section 4.3 states the three observations that would falsify the claim. "
"A supplementary file carries the arithmetic behind all four checks as Tables S1-S3, so a reviewer can audit every "
"value without leaving the submission.",
f"Three recent papers map adjacent ground and are credited explicitly in the text: Lu and colleagues on post-treatment "
"amyloid level as the main predictor of outcome, Cummings and colleagues on the importance of clearing below 15-25 "
"Centiloid, and Pang and colleagues on the ratio between cleared and required clearance. What this manuscript adds is "
"(i) an absolute, patient-level formulation in points per year and months bought, (ii) a decomposition of individual "
"decline against amyloid, p-tau and vascular burden in a real cohort, and (iii) a decision-theoretic justification for a "
"trial that has not been run.",
f"The topic sits within the journal's remit in three senses: it evaluates what a drug class can deliver rather than what "
"a single agent can deliver; its conclusions bear directly on maintenance dosing, treatment duration, eligibility and "
"the cost-effectiveness of a class that is being rolled out at scale in older patients; and it is written for the "
"prescriber's and the payer's question rather than the molecular biologist's — how much benefit a course buys, which "
"patients have least to gain, and what a point of benefit should cost.",
"Declarations: I am the sole author; the work received no funding and I have no competing interests; the manuscript is "
"not under consideration elsewhere; ADNI data were used under the standard data-use agreement and all analysis code is "
"deposited at https://github.com/Benjaminotuya1/amyloid-ceiling; AI-assisted tools were used for language editing and "
"code drafting, with all numerical output verified against the deposited scripts, and this is disclosed in the manuscript.",
"If the manuscript is considered suitable, I would be glad to suggest reviewers with expertise in amyloid PET "
"quantification, trial design in early Alzheimer's disease, and geriatric pharmacotherapy.",
"Yours sincerely,",
]
for t in paras:
    p(d, t, size=10.5, align="just", after=8)
p(d, "Benjamin Goodluck Otuya, MSc", size=10.5, bold=True, after=2)
p(d, "Ahmadu Bello University, Zaria", size=10, after=2)
p(d, "ORCID 0009-0005-9583-6728  |  otuyabenjamin2000@gmail.com", size=10, after=2)
for _ in range(6):
    try:
        d.save(os.path.join(PKG, "01_Cover_Letter.docx")); break
    except PermissionError:
        time.sleep(5)
else:
    d.save(os.path.join(os.environ.get("TEMP", PKG), "01_Cover_Letter.docx")); print("cover letter written to TEMP (locked)")
print("title page and cover letter rebuilt")
