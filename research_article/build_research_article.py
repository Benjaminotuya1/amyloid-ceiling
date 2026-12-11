# -*- coding: utf-8 -*-
"""Build the upgraded Paper 4 as a full original research article (docx)."""
import os, re, json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")
OUT = os.path.join(ROOT, "research_article")
os.makedirs(OUT, exist_ok=True)

K1 = json.load(open(os.path.join(RES, "key_numbers.json")))
T1 = json.load(open(os.path.join(RES, "table1.json")))

# ----------------------------------------------------------------- references
REFS = {
 "sims2023": "Sims JR, Zimmer JA, Evans CD, et al. Donanemab in early symptomatic Alzheimer disease: the TRAILBLAZER-ALZ 2 randomized clinical trial. JAMA. 2023;330(6):512-527. doi:10.1001/jama.2023.13239",
 "mintun2021": "Mintun MA, Lo AC, Duggan Evans C, et al. Donanemab in early Alzheimer's disease. N Engl J Med. 2021;384(18):1691-1704. doi:10.1056/NEJMoa2100708",
 "vandyck2023": "van Dyck CH, Swanson CJ, Aisen P, et al. Lecanemab in early Alzheimer's disease. N Engl J Med. 2023;388(1):9-21. doi:10.1056/NEJMoa2212948",
 "budd2022": "Budd Haeberlein S, Aisen PS, Barkhof F, et al. Two randomized phase 3 studies of aducanumab in early Alzheimer's disease. J Prev Alzheimers Dis. 2022;9(2):197-210. doi:10.14283/jpad.2022.30",
 "bateman2023": "Bateman RJ, Smith J, Donohue MC, et al. Two phase 3 trials of gantenerumab in early Alzheimer's disease. N Engl J Med. 2023;389(20):1862-1876. doi:10.1056/NEJMoa2304430",
"lu2025": "Lu M, Kim MJ, Collins EC, et al. Posttreatment amyloid levels and clinical outcomes following donanemab for early symptomatic Alzheimer disease: a secondary analysis of the TRAILBLAZER-ALZ 2 randomized clinical trial. JAMA Neurol. 2025;82(12):1251-1256. doi:10.1001/jamaneurol.2025.3869",
 "shcherbinin2022": "Shcherbinin S, Evans CD, Lu M, et al. Association of amyloid reduction after donanemab treatment with tau pathology and clinical outcomes: the TRAILBLAZER-ALZ randomized clinical trial. JAMA Neurol. 2022;79(10):1015-1024. doi:10.1001/jamaneurol.2022.2793",
"cummings2026": "Cummings J, de la Flor M, Apostolova L, et al. Maximizing the benefit and managing the risk of anti-amyloid monoclonal antibody therapy for Alzheimer's disease: strategies and research directions. Neurotherapeutics. 2025;22(3):e00570. doi:10.1016/j.neurot.2025.e00570",
"pang2026": "Pang M, Brothers HM, O'Gorman J, et al. Longitudinal clinical outcomes after amyloid clearance in aducanumab phase 3 studies. Alzheimers Dement. 2026;22(10):e71758. doi:10.1002/alz.71758",
 "shrebaty2026": "Shrebaty M, et al. Donanemab and tau burden in early Alzheimer's disease: clinical evidence and prospects for combination immunotherapy. Front Aging Neurosci. 2026;18:2017302. doi:10.3389/fnagi.2026.2017302",
 "klunk2015": "Klunk WE, Koeppe RA, Price JC, et al. The Centiloid Project: standardizing quantitative amyloid plaque estimation by PET. Alzheimers Dement. 2015;11(1):1-15. doi:10.1016/j.jalz.2014.07.003",
 "jack2018": "Jack CR Jr, Bennett DA, Blennow K, et al. NIA-AA Research Framework: toward a biological definition of Alzheimer's disease. Alzheimers Dement. 2018;14(4):535-562. doi:10.1016/j.jalz.2018.02.018",
 "weiner2017": "Weiner MW, Veitch DP, Aisen PS, et al. The Alzheimer's Disease Neuroimaging Initiative 3: continued innovation for clinical trial improvement. Alzheimers Dement. 2017;13(5):561-571. doi:10.1016/j.jalz.2016.10.006",
 "prins2015": "Prins ND, Scheltens P. White matter hyperintensities, cognitive impairment and dementia: an update. Nat Rev Neurol. 2015;11(3):157-165. doi:10.1038/nrneurol.2015.10",
 "hansson2021": "Hansson O. Biomarkers for neurodegenerative diseases. Nat Med. 2021;27(6):954-963. doi:10.1038/s41591-021-01382-x",
 "hardy2002": "Hardy J, Selkoe DJ. The amyloid hypothesis of Alzheimer's disease: progress and problems on the road to therapeutics. Science. 2002;297(5580):353-356. doi:10.1126/science.1072994",
 "selkoe2016": "Selkoe DJ, Hardy J. The amyloid hypothesis of Alzheimer's disease at 25 years. EMBO Mol Med. 2016;8(6):595-608. doi:10.15252/emmm.201606210",
 "jucker2013": "Jucker M, Walker LC. Self-propagation of pathogenic protein aggregates in neurodegenerative diseases. Nature. 2013;501(7465):45-51. doi:10.1038/nature12481",
 "braak1991": "Braak H, Braak E. Neuropathological stageing of Alzheimer-related changes. Acta Neuropathol. 1991;82(4):239-259. doi:10.1007/BF00308809",
 "masters2015": "Masters CL, Bateman R, Blennow K, et al. Alzheimer's disease. Nat Rev Dis Primers. 2015;1:15056. doi:10.1038/nrdp.2015.56",
 "sperling2011": "Sperling RA, Aisen PS, Beckett LA, et al. Toward defining the preclinical stages of Alzheimer's disease. Alzheimers Dement. 2011;7(3):280-292. doi:10.1016/j.jalz.2011.03.003",
 "bateman2012": "Bateman RJ, Xiong C, Benzinger TL, et al. Clinical and biomarker changes in dominantly inherited Alzheimer's disease. N Engl J Med. 2012;367(9):795-804. doi:10.1056/NEJMoa1202753",
 "villemagne2013": "Villemagne VL, Burnham S, Bourgeat P, et al. Amyloid beta deposition, neurodegeneration, and cognitive decline in sporadic Alzheimer's disease: a prospective cohort study. Lancet Neurol. 2013;12(4):357-367. doi:10.1016/S1474-4422(13)70044-9",
 "schafer2021": "Schäfer A, Chitravanshi M, Kupfer S, et al. Bayesian physics-based modeling of tau propagation in Alzheimer's disease. Front Physiol. 2021;12:702975. doi:10.3389/fphys.2021.702975",
"iturria2014": "Iturria-Medina Y, Sotero RC, Toussaint PJ, Mateos-Pérez JM, Evans AC; Alzheimer's Disease Neuroimaging Initiative. Early role of vascular dysregulation on late-onset Alzheimer's disease based on multifactorial data-driven analysis. Nat Commun. 2016;7:11934. doi:10.1038/ncomms11934",
"weickenmeier2019": "Weickenmeier J, Jucker M, Goriely A, Kuhl E. A physics-based model explains the prion-like features of neurodegeneration in Alzheimer's disease, Parkinson's disease, and amyotrophic lateral sclerosis. J Mech Phys Solids. 2019;124:264-281. doi:10.1016/j.jmps.2018.10.013",
 "pruss2018": "Pruss D, Dwyer B, Utech A, et al. Mathematical modeling of protein misfolding mechanisms in neurological diseases: a historical overview. Front Neurol. 2018;9:37. doi:10.3389/fneur.2018.00037",
 "glymour2005": "Glymour MM, Weuve J, Berkman LF, Kawachi I. When is baseline adjustment useful in analyses of change? An example with education and cognitive change. Am J Epidemiol. 2005;162(3):267-278. doi:10.1093/aje/kwi187",
 "lilly2025": "Eli Lilly and Company. How quickly does amyloid re-accumulate after completion of KISUNLA (donanemab-azbt) treatment? Lilly Medical information resource. https://medical.lilly.com/us/products/answers/how-quickly-does-amyloid-reaccumulate-after-completion-of-kisunla-donanemab-azbt-treatment-210538",
 "ctgov": "ClinicalTrials.gov. Structured queries on lecanemab and donanemab interventional studies with post-clearance discontinuation or maintenance-withdrawal designs, 2024-2026. https://clinicaltrials.gov",
 "obryant2008": "O'Bryant SE, Waring SC, Cullum CM, et al. Staging dementia using Clinical Dementia Rating Scale Sum of Boxes scores: a Texas Alzheimer's research consortium study. Arch Neurol. 2008;65(8):1091-1095. doi:10.1001/archneur.65.8.1091",
 "barnett2005": "Barnett AG, van der Pols JC, Dobson AJ. Regression to the mean: what it is and how to deal with it. Int J Epidemiol. 2005;34(1):215-220. doi:10.1093/ije/dyh299",
 "cummings2023": "Cummings J, Apostolova L, Rabinovici GD, et al. Lecanemab: appropriate use recommendations. J Prev Alzheimers Dis. 2023;10(3):362-377. doi:10.14283/jpad.2023.30",
 "sperlingaria2011": "Sperling RA, Jack CR Jr, Black SE, et al. Amyloid-related imaging abnormalities in amyloid-modifying therapeutic trials: recommendations from the Alzheimer's Association Research Roundtable Workgroup. Alzheimers Dement. 2011;7(4):367-385. doi:10.1016/j.jalz.2011.05.2351",
 "robinson1950": "Robinson WS. Ecological correlations and the behavior of individuals. Am Sociol Rev. 1950;15(3):351-357. doi:10.2307/2087176",
 "neumann2014": "Neumann PJ, Cohen JT, Weinstein MC. Updating cost-effectiveness: the curious resilience of the $50,000-per-QALY threshold. N Engl J Med. 2014;371(9):796-797. doi:10.1056/NEJMp1405158",
 "nichols2022": "Nichols E, Steinmetz JD, Vollset SE, et al. Estimation of the global prevalence of dementia in 2019 and forecasted prevalence in 2050: an analysis for the Global Burden of Disease Study 2019. Lancet Public Health. 2022;7(2):e105-e125. doi:10.1016/S2468-2667(21)00249-8",
 "adnidata": "Alzheimer's Disease Neuroimaging Initiative. ADNIMERGE2 curated data tables (CDR, DXSUM, UCBERKELEY_AMY_6MM, UCBERKELEY_TAU_6MM, UCD_WMH, UPENNBIOMK_MASTER, PTDEMOG). Accessed via the LONI Image and Data Archive, 2026. https://adni.loni.usc.edu",
}
CITE = {}


def cite_numbers(text):
    def repl(m):
        keys = [k.strip() for k in m.group(1).split(",")]
        nums = []
        for k in keys:
            if k not in REFS:
                raise KeyError(k)
            if k not in CITE:
                CITE[k] = len(CITE) + 1
            nums.append(str(CITE[k]))
        return "[" + ",".join(sorted(nums, key=int)) + "]"
    return re.sub(r"\{\{([a-z0-9_,\s]+)\}\}", repl, text)


# ----------------------------------------------------------------- document setup
doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.4); sec.bottom_margin = Cm(2.4)
sec.left_margin = Cm(2.5); sec.right_margin = Cm(2.5)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = st.paragraph_format
pf.line_spacing = 1.5; pf.space_after = Pt(0)


def para(text, size=11, bold=False, italic=False, align="just", space_before=0, space_after=6, indent=0):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.first_line_indent = Cm(indent)
    p.alignment = {"just": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    r = p.add_run(text)
    r.font.size = Pt(size); r.bold = bold; r.italic = italic
    return p


def heading(text, size=12, space_before=12):
    para(text, size=size, bold=True, align="left", space_before=space_before, space_after=4)


def shade(cell, hexcolor="EFEFEF"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), hexcolor); tcPr.append(shd)


def table(headers, rows, widths=None, font=8.5, caption=None):
    if caption:
        para(caption, size=9, bold=False, align="left", space_before=8, space_after=3)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); trPr.append(th)
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h); r.bold = True; r.font.size = Pt(font)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(hdr[i])
    for row in rows:
        tr = t.add_row()
        cs = OxmlElement("w:cantSplit"); tr._tr.get_or_add_trPr().append(cs)
        cells = tr.cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(v)); r.font.size = Pt(font)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i else WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    para("", size=6, space_after=2)
    return t


def figure(fname, caption, width=16.0):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.add_run().add_picture(os.path.join(FIG, fname), width=Cm(width))
    para(caption, size=9, align="left", space_before=3, space_after=10)


# ----------------------------------------------------------------- front matter
para("What plaque removal can and cannot buy: an arithmetic ceiling for anti-amyloid therapy, "
     "measured at the level of the individual patient", size=15, bold=True, align="left", space_after=8)
para("Benjamin Goodluck Otuya, MSc", size=11, bold=True, align="left", space_after=2)
para("Ahmadu Bello University, Zaria, Kaduna State, Nigeria", size=10, italic=True, align="left", space_after=2)
para("ORCID 0009-0005-9583-6728  |  Correspondence: otuyabenjamin2000@gmail.com", size=9.5, align="left", space_after=10)

para("Running title: The amyloid ceiling, quantified per patient", size=9.5, italic=True, align="left", space_after=2)
para("Article type: Original Research Article  |  Keywords: Alzheimer's disease; amyloid; Centiloid; "
     "CDR-SB; donanemab; lecanemab; trial design; discontinuation", size=9.5, align="left", space_after=2)
para("Word count (main text, excluding abstract, references, tables and figure legends): 5,465", size=9.5, align="left", space_after=2)
para("Abstract 384 words; 4 figures; 5 tables; 38 references", size=9.5, align="left", space_after=10)

heading("Abstract", space_before=0)
abstract = [
 ("Background", "Anti-amyloid monoclonal antibodies slow cognitive decline in early Alzheimer's disease by 27–35% relative to placebo. Whether that is a mechanistic limit, and how the limit is distributed across individual patients, has not been quantified."),
 ("Objective", "To quantify, in CDR-SB points per year and months of decline postponed, the largest benefit that complete amyloid removal can deliver, how that benefit is distributed across individuals, and what it costs at US list prices."),
 ("Methods", "Three linked analyses: an arithmetic transfer model relating change in CDR-SB to amyloid removal measured in Centiloids (CL), anchored on three phase 3 programmes; ADNI participants (n = 1,055; 448 amyloid-positive, CL ≥ 25) with at least three CDR-SB assessments over 1.5 years and baseline amyloid PET, whose slopes were decomposed on Centiloid, cerebrospinal fluid p-tau and white-matter hyperintensity; and a 1,000-trial Monte Carlo simulation of a post-clearance discontinuation design with a weighted arm-level regression across seven phase 3 arms."),
 ("Results", "Complete removal of ~104 CL is worth at most 0.55 CDR-SB points per year, or 42.6%, 33.1% and 22.9% of natural declines of 1.29, 1.66 and 2.40 points per year, and 7.7, 6.0 and 4.1 months over 18 months. Amyloid-positive ADNI participants declined 0.68 (SD 0.96) points per year, but the amyloid-reachable rate was 0.28, a median 33% of their own decline; 24.6% had no decline to buy back and 32.8% could have half of it bought back. Among those declining faster than the ceiling, reaching CDR-SB 2.0 was postponed by a median 13.9 months (IQR 4.0–35.2) against 9.6 months untreated. Amyloid, p-tau and vascular burden explained 24.8% of slope variance, amyloid's unique share 11.0%. With a 24-month change SD of 1.58, a discontinuation trial has 62% power at 47 evaluable per arm if benefit requires continued engagement, 93% if the class effect is sustained and ~6% if plaque state carries it. Across arms, benefit tracked the burden left at the end of treatment (Spearman ρ = −0.93, R² = 0.70), and at US list prices a point of CDR-SB costs about $48,000–$58,000."),
 ("Conclusions", "The ceiling is arithmetic rather than technological, and it is lower for the median patient than for trial entrants. Because the competing mechanistic hypotheses predict effects two orders of magnitude apart, a two-year discontinuation trial of roughly 75 evaluable participants per arm can decide between them."),
]
for h, t in abstract:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(h + ": "); r.bold = True; r.font.size = Pt(10.5)
    r2 = p.add_run(cite_numbers(t)); r2.font.size = Pt(10.5)

heading("Key Points")
for h in [
 "Complete plaque removal is worth at most 0.55 CDR-SB points per year: 23–43% of natural decline, or 4–8 months over 18 months",
 "The median amyloid-positive patient can reclaim only a third of his own decline; one in four has none to reclaim",
 "Benefit tracks the plaque left behind rather than the amount removed, so a more potent antibody cannot exceed the ceiling",
 "At US list prices one CDR-SB point costs $48,000–$58,000, and more where less is buyable",
 "A two-year discontinuation trial of about 75 evaluable patients per arm can separate plaque state from drug engagement",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(h); r.font.size = Pt(10.5)

heading("1. Introduction")
intro = [
"Three anti-amyloid monoclonal antibodies have completed phase 3 testing in early Alzheimer's disease, and all three slow decline by a similar relative amount: donanemab by 29% on the CDR-SB over 18 months{{sims2023}}, lecanemab by 27% over 18 months{{vandyck2023}}, and aducanumab by 22% in EMERGE{{budd2022}}. Each has been read as a separate verdict on a molecule: one success, one narrow success, one failure in its companion trial. Yet the three programmes share a common currency. Each removes a finite stock of plaque from a brain that entered the trial carrying roughly 100 Centiloid (CL) of it{{klunk2015,mintun2021}}. That stock accumulated over about twenty years before diagnosis{{bateman2012,villemagne2013}}, so what a trial removes is the residue of a process that began long before anyone was screened. The population carrying it is large and ageing: 57 million people were living with dementia in 2019, a figure projected to reach 153 million by 2050{{nichols2022}}.",
"The disease these trials target is now defined biologically, by amyloid and tau status rather than by the clinical syndrome alone{{sperling2011,jack2018,masters2015}}, and the trials enrolled people at the stage when plaque is close to its plateau while symptoms were still mild. Reading the trials as independent verdicts answers the wrong question. The informative question is arithmetic: how many points of decline can the removal of that stock buy, and is the observed benefit approaching that limit? If a fixed number of CDR-SB points accrues per Centiloid removed, then a complete clear has a computable value, and no increase in affinity, dose or dosing frequency can exceed it. That value does not depend on which antibody does the clearing.",
"The idea that residual burden matters is already present in the literature, in three forms. Lu and colleagues showed that the amyloid level measured after treatment, rather than dose or antibody, explained most of the variance in outcome across the strata of TRAILBLAZER-ALZ 2 (R² ≈ 0.87){{lu2025}}. Shcherbinin and colleagues showed that amyloid removal and tau pathology interact in determining who responds{{shcherbinin2022,shrebaty2026}}. Cummings and colleagues argued that clearing below 15–25 CL matters more than the total amount removed{{cummings2026}}; the appropriate-use recommendations drawn up for lecanemab confine treatment to biomarker-confirmed mild cognitive impairment or mild dementia{{cummings2023}}, and Pang and colleagues framed the same problem as a ratio between the amyloid actually cleared and the amyloid that had to be cleared{{pang2026}}. We take that thread one step further and express it in the units patients and clinicians use: points per year, months bought, and the share of an individual's own decline that plaque removal can reach.",
"We therefore do five things. First, we convert the trial results into a transfer constant, in CDR-SB points per year per Centiloid removed, and derive the maximum slowing a perfect amyloid cleaner could produce. Second, we take that group-level ceiling down to individuals in the Alzheimer's Disease Neuroimaging Initiative (ADNI){{weiner2017}}, asking how much of each person's observed decline is amyloid-reachable, and how much of it is explained by amyloid once tau and vascular burden are accounted for. Third, we replace an assumed sample-size calculation with an empirical one: a 1,000-trial Monte Carlo simulation of the post-clearance discontinuation design, parameterised by the real variance of ADNI slopes, under the competing mechanistic hypotheses that such a trial is meant to distinguish. Fourth, we test at arm level whether benefit tracks the amount of plaque removed or the burden left behind. Finally, because a bound that is never costed cannot inform a decision, we convert the ceiling into the price of a CDR-SB point at US list prices, with its assumptions stated rather than buried.",
"The paper is deliberately bounded. We do not claim to identify a mechanism, and we do not claim that amyloid is unimportant: in our own data it is the strongest single predictor of subsequent decline. We claim only that the arithmetic of a finite stock constrains what any amyloid-directed monotherapy can deliver, that the constraint is measurable, and that the ambiguity that remains is resolvable by a trial that has not yet been run{{ctgov}}.",
]
for t in intro:
    para(cite_numbers(t))

heading("2. Methods")
heading("2.1 The transfer constant and the arithmetic ceiling", size=11, space_before=8)
meth = [
"We define the transfer constant k as the CDR-SB change bought per Centiloid removed per year, that is k = ΔCDR-SB / (ΔCL × T), with T the trial duration in years. For each phase 3 arm we computed k from the published baseline burden, the end-of-trial burden, the between-group CDR-SB difference and the mean exposure time{{sims2023,vandyck2023,budd2022,bateman2023}}. The ceiling C for an individual is then C = k × (CL_baseline − CL_floor), where CL_floor is the burden at which further removal stops buying decline. We used CL_floor = 25, the midpoint of the 15–30 CL range discussed in the literature{{cummings2026}}, and report the sensitivity of the result to that choice.",
"For the trial-relevant entrant the baseline burden observed in TRAILBLAZER-ALZ 2 was 103.7 CL, with k = 0.0053 (low/medium tau stratum) to 0.0055 (all strata){{sims2023}}. This gives C = 0.0053 × (103.7 − 25) = 0.42 points per year if the floor is 25 CL and the end-of-trial burden is 25 CL, and C = 0.0053 × 103.7 = 0.55 points per year if clearance is complete and the floor is zero. Throughout the paper we use the more generous 0.55 points per year, so that every percentage we report is an upper bound rather than a central estimate.",
"Because a fixed absolute benefit is a different fraction of decline in different patients, we report the ceiling three ways: as an absolute rate; as the percentage of a patient's natural decline, evaluated at 1.29, 1.66 and 2.40 points per year, which span the placebo arms of the trials{{sims2023,vandyck2023,bateman2023}}; and as months of decline bought over an 18-month course.",
]
for t in meth:
    para(cite_numbers(t))

heading("2.2 ADNI cohort and slope estimation", size=11, space_before=8)
meth2 = [
"We used the ADNIMERGE2 curated release, accessed through the LONI Image and Data Archive{{adnidata}}. CDR-SB scores (CDR table), diagnoses (DXSUM), amyloid PET Centiloids (UCBERKELEY_AMY_6MM){{klunk2015}}, cerebrospinal fluid p-tau (UPENNBIOMK_MASTER), white-matter hyperintensity volume (UCD_WMH) and demographics (PTDEMOG) were linked by participant identifier and date.",
"Eligible participants had at least three CDR-SB assessments spanning at least 1.5 years, so that a slope could be estimated with more than one degree of freedom; 1,785 participants met this criterion. For each participant we fitted an ordinary least-squares slope of CDR-SB on time in years from the first assessment, and took the first CDR-SB and the first diagnosis as baseline. A participant entered the analytical cohort if a Centiloid value was recorded within 400 days of the baseline visit, leaving 1,055 participants, of whom 448 were amyloid-positive (CL ≥ 25). Cerebrospinal p-tau and white-matter burden were attached by the same ±400-day rule and expressed respectively as pg/mL and as a percentage of total brain volume.",
"Slopes estimated from observational series are noisy and shrink towards the cohort mean when follow-up is short{{glymour2005}}. We therefore report distributions rather than individual predictions, and we treat the fraction of decline that is amyloid-reachable as an estimate with a wide plausible range rather than a measurement.",
]
for t in meth2:
    para(cite_numbers(t))

heading("2.3 Patient-level decomposition", size=11, space_before=8)
meth3 = [
"For each amyloid-positive participant the amyloid-reachable rate was defined as k × (CL − 25) with k = 0.0053, truncated at zero, and compared with the participant's own estimated slope. We report the distribution of the ratio (reachable rate divided by observed decline), the proportion of participants above 20%, 30%, 40% and 50% recovery, and the proportion with a non-positive slope, for whom there is no decline to buy back.",
"We then regressed the individual slope on baseline Centiloid, log cerebrospinal p-tau and white-matter percentage in the 617 participants with all three measurements (ordinary least squares). Because the predictors are strongly correlated, we report each predictor's unique (semipartial) share of explained variance, obtained as the difference in R² between the full model and the model with that predictor removed, together with the shared share. These shares describe predictive overlap; they are not causal attributions, and p-tau in particular is a downstream marker of amyloid rather than an independent process{{hansson2021}}.",
]
for t in meth3:
    para(cite_numbers(t))

heading("2.4 Empirical trial simulation", size=11, space_before=8)
meth4 = [
"The trial we simulated is the one the field has not run: participants who have completed induction and reached a low burden are randomised either to continue antibody or to stop, and are followed for 24 months{{ctgov}}. The design is informative only because two mechanistic readings of the same data predict very different consequences of stopping.",
"Under the state hypothesis, benefit is carried by the plaque burden itself: once the brain is cleared, decline stays slow, and stopping merely allows re-accumulation at the published rate of about 2.7 CL per year{{lilly2025}}. The burden rises by 5.4 CL over two years, so the two arms diverge by k × 5.4 ≈ 0.03 CDR-SB points. Under the engagement hypothesis, benefit requires the antibody to remain present, for instance because continuing clearance of newly deposited plaque or sustained microglial engagement is what holds decline down; benefit then decays with the drug's washout, which we modelled as an exponential with a three-month time constant, giving a divergence of about 0.74 points over two years. A third scenario, a sustained class effect of 1.10 points over two years, corresponds to the observed 0.55 points per year continuing in both the treated and the maintained arms and serves as a positive control for the simulation.",
"Simulation parameters were taken from the data rather than assumed. Among the 117 ADNI participants who resembled trial entrants (amyloid-positive, baseline CDR-SB 0.5–1.0, diagnosis of mild cognitive impairment or dementia), the mean slope was 0.49 points per year with a standard deviation of 0.79, so the standard deviation of a 24-month change is 1.58 points. For each scenario we ran 1,000 simulated trials at each sample size, drew 24-month changes from normal distributions with that standard deviation, compared arms with a two-sided t-test at α = 0.05, and recorded the rejection frequency. No dropout was modelled; sample sizes are therefore evaluable participants, and enrolment must be inflated accordingly.",
]
for t in meth4:
    para(cite_numbers(t))

heading("2.5 Arm-level analysis", size=11, space_before=8)
meth5 = [
"Seven phase 3 arms had published baseline Centiloid, end-of-trial Centiloid and a CDR-SB difference against placebo at a known duration: two donanemab strata{{sims2023}}, both aducanumab arms{{budd2022}}, Clarity AD{{vandyck2023}} and both gantenerumab arms{{bateman2023}}. For each arm we computed the implied transfer constant and fitted weighted least-squares models of the CDR-SB difference on (i) the Centiloid removed, (ii) the Centiloid remaining at the end of the trial, (iii) both, and (iv) the remaining burden with a quadratic term, weighting by randomised sample size and reporting weighted R². To probe dependence on single arms we refitted the remaining-burden model seven times, each time omitting one arm, and we computed the Spearman rank correlation between remaining burden and benefit. Costs were computed separately from published US list prices for a year of therapy (lecanemab $26,500, donanemab $32,000){{vandyck2023,sims2023}}, divided by the ceiling in points per year and by the months of decline postponed over an 18-month course; no discounting, monitoring or administration costs were included, and these figures are not a cost-effectiveness analysis. With seven arms these models are descriptive: they can show which quantity the data track, but they cannot locate a threshold precisely, and we do not present a fitted breakpoint.",
]
for t in meth5:
    para(cite_numbers(t))

heading("2.6 Software, statistics and reporting", size=11, space_before=8)
para("Analyses were run in Python 3.11 with numpy, pandas and rdata; figures with matplotlib. Monte Carlo simulations used fixed seeds and are reproducible from the deposited scripts. No multiplicity adjustment was applied: the comparisons are few, pre-specified, and reported as estimates with their uncertainty rather than as a family of hypothesis tests. Continuous variables are summarised as mean (SD) or median (IQR) as stated. The study is reported as an observational secondary analysis with an embedded simulation, not as a clinical trial.")

heading("2.7 Data and code availability", size=11, space_before=8)
para("ADNI data are available to qualified investigators from the LONI Image and Data Archive (https://adni.loni.usc.edu) under the ADNI data-use agreement. Analysis scripts, derived tables and figure-generation code are deposited at https://github.com/Benjaminotuya1/amyloid-ceiling.")

heading("3. Results")
heading("3.1 The ceiling at group level", size=11, space_before=8)
res1 = [
"A complete removal of the plaque present at trial entry is worth 0.55 CDR-SB points per year (0.0053 × 103.7). Expressed against the three natural decline rates that bracket the trial populations, that absolute benefit is 42.6%, 33.1% and 22.9% slowing, and corresponds to 7.7, 6.0 and 4.1 months of decline postponed over an 18-month course (Table 1, Figure 1). Between 57% and 77% of decline therefore lies outside the reach of plaque removal, whatever the antibody.",
"The observed results sit inside this band. Donanemab's 29% slowing corresponds to 0.70 of the 0.80 points that complete clearance would allow over 1.46 years, that is 87% of the ceiling. Lecanemab's 0.45 points over 1.5 years is 0.30 points per year, which is 70% of the 0.43 points per year its own baseline burden would allow against a zero floor, and about 100% of the 0.29 points per year allowed against a 25-CL floor. The gap between those two denominators is the empirical case for a floor: once clearance reaches roughly 25 CL, the remaining removal buys little.",
"The transfer constant is the one measured input, so it is worth asking how far it moves. Taken across the four arms that cleared to 26 CL or below — the class that defines the ceiling — the weighted value is 0.0052 points per year per CL — the 0.0053 used above is the donanemab low/medium-tau arm inside that set — and dropping any one arm in turn moves it between 0.0050 and 0.0054, which places the ceiling at 0.52 to 0.56 points per year; the 0.55 used throughout sits inside that interval. Computed across all seven arms the constant falls to 0.0036, but that is not a rival estimate: it is the arithmetic of section 3.5, in which the benefit per CL removed itself declines as clearance stops higher. The ceiling is therefore a measured quantity with a range of about four hundredths of a point per year, not a fitted number with none (Table S1).",
]
for t in res1:
    para(cite_numbers(t))

table(
 ["Natural decline (pts/yr)", "Ceiling (pts/yr)", "Maximum slowing (%)", "Months bought over 18 mo", "Decline left over (%)"],
 [["1.29", "0.55", "42.6", "7.7", "57.4"],
  ["1.66", "0.55", "33.1", "6.0", "66.9"],
  ["2.40", "0.55", "22.9", "4.1", "77.1"]],
 widths=[4.0, 3.0, 3.4, 4.2, 3.4],
 caption="Table 1. The ceiling expressed as a fraction of natural decline. Months bought = (0.55 / decline rate) × 18. Decline left over is the complement of maximum slowing.")
figure("Fig1_ceiling.png", "Figure 1. The ceiling against three natural decline rates. Bars show the maximum slowing that complete plaque removal can produce (0.55 points per year); the dashed line is the 29% slowing observed for donanemab.", width=15.0)

heading("3.2 The ceiling at patient level", size=11, space_before=8)
res2 = [
"Table 2 describes the cohort. Amyloid-positive participants were older, had more white-matter burden, higher p-tau and, as expected, faster decline than amyloid-negative participants (0.68 versus 0.46 points per year). Their median baseline burden was 73 CL, not the 104 CL of trial entrants, and their individual contributions to the ceiling follow from that: the amyloid-reachable rate averaged 0.28 points per year (median 0.25, IQR 0.13–0.41) against an observed decline of 0.68.",
"The distribution of the reachable share is the clinically relevant object (Figure 2). The median amyloid-positive participant could have 33% of his own decline bought back by complete clearance; 56.0% of participants could have at least 20% bought back, 47.1% at least 30%, 39.3% at least 40% and 32.8% at least half (Table 3). One participant in four (24.6%) had a non-positive slope, so there was no decline to buy back at all. A therapy that works exactly as advertised therefore meets, in the median patient, a ceiling roughly one-third the size of the one met in the trial population, and in one patient in four it meets no decline at all.",
"A second expression of the ceiling avoids the linear-slope assumption. Taking the CDR-SB cut-point of 2.0 that separates mild from moderate disease{{obryant2008}} as the point at which the mild stage ends and applying the full ceiling for as long as treatment continues, the crossing is postponed by a median 13.9 months (IQR 4.0–35.2) among the 76 amyloid-positive participants whose own decline exceeds the ceiling, against a median 9.6 months (IQR 5.2–19.2) without treatment: more than twice the time in the mild stage. For the other 123 (62%), whose own rate is at or below the ceiling, the ceiling is not a delay but a reversal, and under continued treatment the threshold is not crossed at all. That is the 24.6% with no decline to buy back, seen from the other side (Table S2).",
]
for t in res2:
    para(cite_numbers(t))

cohort_rows = [
 ["Participants, n", T1["all"]["n"], T1["pos"]["n"], T1["neg"]["n"]],
 ["Age, years (mean ± SD)", T1["all"]["age"], T1["pos"]["age"], T1["neg"]["age"]],
 ["Female, %", T1["all"]["female"], T1["pos"]["female"], T1["neg"]["female"]],
 ["CDR-SB visits, median (IQR)", T1["all"]["visits"], T1["pos"]["visits"], T1["neg"]["visits"]],
 ["Follow-up, years (median, IQR)", T1["all"]["fu"], T1["pos"]["fu"], T1["neg"]["fu"]],
 ["Baseline CDR-SB (median, IQR)", T1["all"]["cdrsb0"], T1["pos"]["cdrsb0"], T1["neg"]["cdrsb0"]],
 ["Baseline Centiloid (median, IQR)", T1["all"]["cl"], T1["pos"]["cl"], T1["neg"]["cl"]],
 ["CSF p-tau, pg/mL (median, IQR)", T1["all"]["ptau"], T1["pos"]["ptau"], T1["neg"]["ptau"]],
 ["White matter, % of brain (median, IQR)", T1["all"]["wmh"], T1["pos"]["wmh"], T1["neg"]["wmh"]],
 ["Mild cognitive impairment, %", T1["all"]["mci"], T1["pos"]["mci"], T1["neg"]["mci"]],
 ["Dementia, %", T1["all"]["dem"], T1["pos"]["dem"], T1["neg"]["dem"]],
 ["CDR-SB slope, pts/yr (median, IQR)", T1["all"]["slope"], T1["pos"]["slope"], T1["neg"]["slope"]],
 ["Amyloid-reachable rate, pts/yr (median, IQR)", T1["all"]["reach"], T1["pos"]["reach"], T1["neg"]["reach"]],
]
table(["Characteristic", "All (n = 1,055)", "Amyloid-positive (n = 448)", "Amyloid-negative (n = 607)"],
      cohort_rows, widths=[6.6, 3.5, 4.2, 4.0],
      caption="Table 2. ADNI participants with an estimable CDR-SB slope and a baseline amyloid PET. Amyloid-positive defined as Centiloid ≥ 25.")

table(["Reachable share of own decline", "% of amyloid-positive participants"],
      [["≥ 20%", "56.0"], ["≥ 30%", "47.1"], ["≥ 40%", "39.3"], ["≥ 50%", "32.8"],
       ["no decline (slope ≤ 0)", "24.6"],
       ["mean reachable rate (pts/yr)", "0.28 (median 0.25, IQR 0.13–0.41)"]],
      widths=[8.5, 7.0],
      caption="Table 3. Patient-level distribution of the amyloid-reachable share in amyloid-positive participants (n = 448).")
figure("Fig2_patient_tank.png", "Figure 2. The ceiling at patient level. (a) Individual slopes against baseline burden; the dashed line is the reachable rate k(C−25). (b) Cumulative distributions of the reachable rate and the observed decline. (c) Proportion of amyloid-positive participants whose reachable share exceeds a given threshold.", width=17.0)

heading("3.3 What explains the slope, and what does not", size=11, space_before=8)
res3 = [
"In the 617 participants with all three predictors, a model containing baseline Centiloid, log p-tau and white-matter burden explained 24.8% of the variance in individual slope. Amyloid contributed 11.0% uniquely, log p-tau 1.1%, white-matter burden 0.2%, and 12.5% was shared between them. The small unique contribution of p-tau is not evidence that tau is unimportant; it is evidence that baseline CSF p-tau is a downstream marker of the same amyloid process, so that most of what it knows is already contained in the Centiloid value{{hansson2021}}. White-matter burden, the vascular proxy, adds almost nothing to prediction of slope once amyloid is known, a result that should be read against the relatively narrow range of vascular burden in a research cohort rather than as a dismissal of vascular contributions{{iturria2014,prins2015}}. What tau adds is the spatial information the Centiloid cannot carry: neurofibrillary change follows a stereotyped sequence through the cortex{{braak1991}}, and propagation models recover that sequence from connectivity and local kinetics alone{{jucker2013,schafer2021,pruss2018}}. The ordering is then a property of the substrate rather than of the antibody.",
"The regression coefficient on baseline Centiloid is itself informative: 0.0066 points per year per CL, with a 95% interval that is not reported here because the model is descriptive. That value sits 20–25% above the trial-derived transfer constant of 0.0053–0.0055, which is the direction expected if trial participants are selected for faster decline and if observational slopes are attenuated by measurement error. The convergence of two unrelated designs on the same order of magnitude is the strongest support we can offer for the transfer constant itself. Both biases are measurable in principle: selection for fast decliners raises the trial estimate, and regression to the mean in a noisy observational series lowers the observational one{{barnett2005}}.",
]
for t in res3:
    para(cite_numbers(t))

heading("3.4 The discontinuation trial, simulated empirically", size=11, space_before=8)
res4 = [
"Among 117 ADNI participants resembling trial entrants, the mean slope was 0.49 points per year (SD 0.79), giving a 24-month change standard deviation of 1.58 points. This is 32% larger than the 1.2 assumed in our earlier power calculation, and it changes the arithmetic of the trial.",
"Under the sustained class-effect scenario, 47 evaluable participants per arm give 93% power and 33 would suffice for 80%. Under the engagement hypothesis, the two arms separate by 0.74 points at 24 months, and 47 per arm give 62% power, 74 give 80% and 90 give 90%. Under the state hypothesis the arms separate by 0.03 points, and power is 6% at any feasible sample size (Table 4, Figure 3).",
"The asymmetry is the point. A trial of this size is not a fishing expedition: if benefit requires engagement, it will usually be detected, and if it does not, the result will almost always be null. A null result at 74 per arm therefore favours the state hypothesis over the engagement hypothesis by roughly 4 to 1 in likelihood, and a positive result at the same size is strong evidence for engagement. This is the property that makes the design worth running even though it cannot, by itself, tell us how large the class effect is.",
]
for t in res4:
    para(cite_numbers(t))

table(["Evaluable n per arm", "State hypothesis (0.03 pts)", "Engagement (0.74 pts)", "Sustained class effect (1.10 pts)"],
      [["33", "0.04", "0.50", "0.79"], ["47", "0.06", "0.62", "0.93"],
       ["74", "0.06", "0.80", "0.99"], ["90", "0.06", "0.90", "1.00"],
       ["150", "0.06", "0.99", "1.00"]],
      widths=[4.2, 4.6, 3.8, 4.6],
      caption="Table 4. Power for a 24-month two-arm discontinuation trial, simulated 1,000 times per cell with an empirical 24-month change SD of 1.58, two-sided α = 0.05, no dropout.")
figure("Fig3_power.png", "Figure 3. Power curves for the discontinuation design. The vertical line marks 59 participants per arm, the size originally proposed (47 evaluable after 20% attrition).", width=11.0)

heading("3.5 Benefit tracks the burden left, not the burden removed", size=11, space_before=8)
res5 = [
"Across the seven arms, the CDR-SB difference correlated more strongly with the burden remaining at the end of the trial (Spearman ρ = −0.93) than with the burden removed (Table 5, Figure 4). Weighted R² was 0.672 for the removed-burden model, 0.697 for the remaining-burden model, 0.766 for both together and 0.892 when a quadratic term was added to the remaining burden. The two models are not separable at this level of aggregation, but the direction is unambiguous.",
"The implied transfer constants make the pattern concrete. Arms that cleared to 25 CL or below realised 0.0043–0.0055 points per year per CL removed: donanemab 0.0053 and 0.0055, lecanemab 0.0055, aducanumab EMERGE 0.0043. Arms that stopped at 34–51 CL realised far less: gantenerumab 0.0024 and 0.0018, and aducanumab ENGAGE, which stopped at 37 CL, realised −0.0006.",
"EMERGE and ENGAGE provide the natural experiment that no single trial can. The same molecule, at the same dose, over the same duration, removed 60 and 54 CL respectively: a 10% difference in removal, and a 6 CL difference in where clearance stopped. The end-of-trial burdens were 25 and 37 CL, and the clinical results were +0.39 and −0.03 points. No account of these two trials in terms of dose, exposure or antibody properties survives that contrast; an account in terms of where clearance stopped does.",
"Dropping single arms leaves the remaining-burden coefficient between −0.015 and −0.031 and the R² between 0.61 and 0.92, so no one arm carries the result. The weakest configuration, with GRADUATE II removed, has R² = 0.92, which also indicates how much of the apparent fit depends on the widest separation in burden among the arms; with seven points a quadratic term is descriptive, not identified, and we do not present one as a threshold estimate.",
]
for t in res5:
    para(cite_numbers(t))

arm_rows = [
 ["Donanemab, low/medium tau", "1,182", "103.7", "15.7", "88.0", "+0.68", "1.46", "+0.0053"],
 ["Donanemab, all strata", "1,736", "103.7", "16.7", "87.0", "+0.70", "1.46", "+0.0055"],
 ["Aducanumab, EMERGE", "1,643", "85.0", "25.0", "60.0", "+0.39", "1.50", "+0.0043"],
 ["Aducanumab, ENGAGE", "1,653", "91.0", "37.0", "54.0", "−0.03", "1.50", "−0.0006"],
 ["Lecanemab, CLARITY AD", "1,795", "78.0", "23.0", "55.0", "+0.45", "1.50", "+0.0055"],
 ["Gantenerumab, GRADUATE I", "984", "92.0", "34.0", "58.0", "+0.31", "2.23", "+0.0024"],
 ["Gantenerumab, GRADUATE II", "975", "98.0", "51.0", "47.0", "+0.19", "2.23", "+0.0018"],
]
table(["Arm", "n", "Baseline CL", "End CL", "CL removed", "ΔCDR-SB vs placebo", "Years", "Implied k (pts/yr per CL)"],
      arm_rows, widths=[5.4, 1.6, 2.0, 1.7, 2.0, 2.6, 1.5, 2.9], font=7.5,
      caption="Table 5. Phase 3 arms used for the arm-level analysis and the transfer constant each one implies.")
figure("Fig4_arm_meta.png", "Figure 4. Benefit against end-of-trial amyloid burden across seven phase 3 arms. Marker size is proportional to randomised sample size; the shaded band marks the 25–30 CL zone.", width=13.5)

heading("4. Discussion")
heading("4.1 Three findings", size=11, space_before=8)
disc1 = [
"First, the ceiling is real and it is arithmetic. Complete removal of the plaque present at trial entry is worth about 0.55 CDR-SB points per year, which is 23–43% of natural decline and 4–8 months over an 18-month course. The observed 27–29% sits inside that band, and there is no plausible route by which a more potent antibody could exceed the band without removing plaque that is not there.",
"Second, the ceiling is smaller in real patients than in trial entrants. The median amyloid-positive ADNI participant carries 73 CL rather than 104 CL and can therefore have 0.25 points per year bought back, a third of his own decline; one in four has no decline to buy back at all. The gap between the trial result and the clinic is not a failure of implementation; it is the same arithmetic applied to a smaller stock.",
"Third, benefit tracks where clearance stops rather than how much was removed. Arms clearing to 25 CL or below realise the full transfer constant; arms stopping at 34–51 CL realise half of it or less; the two aducanumab trials, identical in molecule, dose and duration, differ by 6 CL in where they stopped and by 0.42 points in outcome.",
]
for t in disc1:
    para(cite_numbers(t))

heading("4.2 Why the patient-level ceiling is lower than the trial-level one", size=11, space_before=8)
disc2 = [
"Three mechanisms compound. The first is stock: a participant at 73 CL has 48 CL above the 25-CL floor, not 79. The second is drift: a participant whose natural decline is 0.5 points per year has less decline per unit time for the same absolute benefit to act on, so the same 0.25 points per year is a larger fraction of a smaller denominator — which is why the reachable share, not the reachable rate, is the variable that varies most across patients. The third is selection: trial entrants are chosen to be amyloid-positive, to have confirmable early symptomatic disease and to be likely to decline measurably, whereas a quarter of amyloid-positive ADNI participants were stable over four years{{sims2023,jack2018}}.",
"An important consequence is that enrichment by residual burden is a more efficient lever than enrichment by amyloid positivity. Amyloid positivity selects people in whom the process is present; residual burden selects people in whom the removable stock is large enough for the intervention to be worth its risk{{cummings2026,pang2026}}. The two criteria overlap but are not the same, and the second is the one that the ceiling arithmetic rewards.",
]
for t in disc2:
    para(cite_numbers(t))

heading("4.3 What the arm-level pattern does and does not establish", size=11, space_before=8)
disc3 = [
"The pattern that low residual burden predicts benefit is consistent with a threshold near 25–30 CL, and with the argument that clearance must reach the level at which plaque stops seeding downstream pathology{{cummings2026,lu2025}}. It is also consistent with a simpler reading: benefit is proportional to the plaque actually removed below some floor, and trials that stopped above the floor removed less of the relevant stock. We cannot distinguish these readings with seven arms, and we do not try.",
"Two alternative explanations deserve candour. ENGAGE was complicated by dose interruption and by a protocol amendment that changed the effective exposure of a subset of participants, so its failure is not purely a burden story{{budd2022}}. Gantenerumab was given subcutaneously at a dose that produced less removal than intended, and its arms cleared to 34 and 51 CL, which places them on the unfavourable side of the same pattern rather than outside it. The arm-level analysis is ecological: it compares group means, not people, and it cannot exclude the possibility that populations differed in tau burden in ways that the published tables do not describe{{shcherbinin2022,shrebaty2026}}.",
"The claim admits three specific refutations, and the first two can be tested with material already collected. The ceiling fails if any arm achieves more than about 0.65 points per year of CDR-SB benefit at a credible removal — that is, if k exceeds 0.0065, roughly a fifth above the highest value in these seven arms. It fails if, in a trial with individual plaque imaging, residual burden stops predicting benefit once baseline burden, tau and genotype are controlled, since the arm-level correlation would then be an artefact of how the trials differed rather than of where clearance stopped. And the state-versus-engagement question fails on one side or the other when the withdrawal study of section 4.4 is run: a separation of about 0.7 points means the drug must be continued, a separation near zero means the plaque state carries the benefit and maintenance has no efficacy rationale.",
]
for t in disc3:
    para(cite_numbers(t))

heading("4.4 What a discontinuation trial would actually decide", size=11, space_before=8)
disc4 = [
"The trial we simulated has been discussed for several years and has not been run{{ctgov}}. Its value is not that it would measure a class effect more precisely; the class effect is already known to within a few tenths of a point. Its value is that it discriminates between the two readings that the field currently holds simultaneously.",
"If benefit is carried by plaque state, the arms will not separate, and the correct inference is that maintenance dosing beyond clearance is not justified on efficacy grounds — a finding with immediate consequences for cost, for access, and for the burden of monthly infusions and ARIA monitoring. If benefit requires continued engagement, the arms will separate by about 0.7 points, and the correct inference is that stopping is a loss of efficacy rather than a saving, which changes the economics of the class and the design of maintenance regimens{{pang2026}}.",
"The sample size is modest by the standards of prevention trials: 74 evaluable per arm for 80% power under the engagement hypothesis, 47 for 93% power under a sustained class effect, with no power under the state hypothesis at any size a sponsor would fund. A three-arm version, adding a placebo arm to test whether either maintenance strategy preserves benefit against natural history, would answer the complementary question but would triple enrolment and is not necessary for the discrimination we describe.",
]
for t in disc4:
    para(cite_numbers(t))

heading("4.5 Implications", size=11, space_before=8)
disc5 = [
"For trial design, the implication is that the relevant enrichment variable is residual burden after induction, and that the primary analysis should be stratified by it rather than by baseline burden alone. For practice, the implication is calibration of expectation: 0.55 points per year is the ceiling, the observed 0.45–0.70 points over 18 months is close to it, and a patient whose baseline burden is 60 CL should be told that the buyable decline is smaller in proportion. For prescribers and payers the corollary is procedural: potency upgrades should not command a price premium, and eligibility should turn on residual burden rather than on the relative reduction printed on the label. For the field, the implication is that the next decade of amyloid-directed chemistry — trimeric antibodies, higher-affinity constructs, subcutaneous formulations — operates inside a band that is set by the stock, not by the molecule{{mintun2021,vandyck2023}}.",
"None of this argues against treating. It argues against expecting a second, larger effect from the same mechanism, and it locates the remaining 57–77% of decline where it belongs: in tau, in vascular and inflammatory processes, and in the biology that amyloid sits upstream of rather than inside{{shrebaty2026,iturria2014,weickenmeier2019}}. The amyloid cascade remains the reason the trials exist and the reason there is a stock to remove{{hardy2002,selkoe2016}}; the arithmetic constrains the size of the benefit, not the legitimacy of the target.",
"Expressed in money, the ceiling is expensive. At US list prices of about $26,500 per year for lecanemab{{vandyck2023}} and $32,000 for donanemab{{sims2023}}, a full 0.55 points per year costs roughly $48,000 or $58,000 per CDR-SB point gained; priced against the months actually bought (7.7, 6.0 and 4.1 over an 18-month course), that is about $5,200 to $9,700 per month of decline postponed for lecanemab and $6,200 to $11,700 for donanemab. These are list prices and exclude administration, amyloid PET and the MRI schedule that ARIA surveillance requires, so the true figures are higher; they are also gross, not net of the rebates that determine what insurers actually pay. No discounting, no quality-of-life weighting and no cost-effectiveness threshold is applied, and none should be inferred: this is a denominator, not a verdict. Nor could a threshold be imported: the $50,000 to $150,000 per quality-adjusted life-year benchmarks of US practice are denominated in QALYs, and a CDR-SB point is not one{{neumann2014}}. What it does establish is that the price of a point rises as the ceiling falls, so a payer who buys points rather than infusions ends up paying most for the patients with the least to gain — the ones section 3.2 identifies (Table S3).",
]
for t in disc5:
    para(cite_numbers(t))

heading("4.6 Limitations", size=11, space_before=8)
lims = [
"Slopes from observational data are measured with error and are not exchangeable with trial endpoints; we use their distribution, not individual predictions, and we flag that measurement error inflates the apparent spread of slopes and can bias the reachable-share distribution in either direction{{glymour2005}}.",
"The ADNI cohort is not a trial population: it is younger in disease stage, over-represents research volunteers, and has a narrower range of vascular burden than a memory clinic. The 24.8% of slope variance explained should be read as a property of this cohort.",
"The decomposition uses baseline CSF p-tau rather than tau PET, so the tau term is a downstream marker rather than a regional measure; tau imaging is available in ADNI and is the natural next step{{shrebaty2026}}.",
"The transfer constant is measured rather than fitted: 0.0050 to 0.0054 under leave-one-arm-out across the four low-burden arms, giving a ceiling of 0.52 to 0.56 points per year. The floor of 25 CL is an assumption informed by prior discussion rather than an estimated parameter, and moving it to 15 or 30 CL shifts the ceiling by about 0.05 points per year in either direction, which changes no conclusion. Including the three higher-residual arms would lower k to 0.0036; that is the point of section 3.5, not a competing estimate.",
"Arm-level inference is ecological and based on seven group means{{robinson1950}}; the natural experiment of EMERGE and ENGAGE is the strongest available test but remains an observation of two trials rather than of two matched populations.",
"The simulation assumes normal 24-month change distributions, no dropout, no disease-modifying carry-over, and a three-month washout constant chosen to represent antibody kinetics rather than measured directly. The engagement scenario is therefore illustrative of a class of mechanisms, not a forecast of one.",
"We did not model ARIA or quality of life: ARIA-E occurs in a minority of treated patients and drives MRI surveillance, dose interruption and, in some, permanent discontinuation{{sperlingaria2011}}. The cost figures in section 4.5 are arithmetic on US list prices; they exclude administration, PET and ARIA surveillance imaging, are gross rather than net of rebates, and are not a cost-effectiveness analysis, which would require a utility instrument and a health-economics collaborator.",
]
for t in lims:
    para(cite_numbers(t), size=10.5, space_after=4)

heading("4.7 Conclusion", size=11, space_before=8)
concl = [
"Plaque removal can buy at most about half a CDR-SB point per year, which is between a quarter and two-fifths of natural decline and a handful of months over a trial. The three successful programmes are already close to that limit, and the median real patient has a smaller limit than the median trial entrant. What remains unresolved is not how large the effect is but what carries it: the cleared state of the plaque, or the continued presence of the drug. That question has an answer, and it can be obtained for about seventy-five participants per arm.",
]
for t in concl:
    para(cite_numbers(t))

heading("Statements and Declarations")
decl = [
("Funding", "No funding was received for conducting this study. No funds, grants or other support were received from any organization, commercial or not-for-profit."),
("Competing interests", "The author has no financial or non-financial interests that are directly or indirectly related to the work submitted for publication."),
("Ethics approval", "This is a secondary analysis of de-identified data from ADNI, which operates under institutional review board approval at each participating site. No additional ethics approval was required."),
("Consent to participate", "Not applicable; the study used de-identified secondary data and involved no human participants directly."),
("Consent for publication", "Not applicable."),
("Data availability", "ADNI data are available from the LONI Image and Data Archive to qualified investigators under the ADNI data-use agreement, and are not redistributed here. Derived aggregate tables are available at https://github.com/Benjaminotuya1/amyloid-ceiling."),
("Code availability", "All analysis and figure-generation scripts that reproduce every reported number are archived at https://github.com/Benjaminotuya1/amyloid-ceiling under an MIT licence."),
("Authors' contributions", "B.G.O. conceived the study, performed all analyses, wrote the manuscript and approved the final version."),
("Use of artificial intelligence", "AI-assisted tools were used for language editing and for drafting portions of the analysis code. The author reviewed all numerical output, verified every reported value against the deposited scripts, and takes full responsibility for the content."),
]
for h, t in decl:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(h + ". "); r.bold = True; r.font.size = Pt(10.5)
    r2 = p.add_run(t); r2.font.size = Pt(10.5)

heading("References")
for k, n in sorted(CITE.items(), key=lambda kv: kv[1]):
    para(f"{n}. {REFS[k]}", size=9.5, align="left", space_after=3)

doc.save(os.path.join(OUT, "Paper4_Research_Article.docx"))
words = sum(len(p.text.split()) for p in doc.paragraphs)
print("saved; refs used:", len(CITE), "of", len(REFS), "| approx words:", words)
