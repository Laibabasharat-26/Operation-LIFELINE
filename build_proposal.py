"""Builds docs/proposal_source.docx and proposal.pdf (2 pages, landscape).
Run from the repo root after pulling commits 20-22:
    python build_proposal.py
Needs: pip install python-docx pypdf ; LibreOffice (soffice) for the PDF export
(or open the .docx in Word and use File > Save As > PDF instead)."""
import glob, re, subprocess, sys, os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT_PT = 8
HEAD = ["Module", "Problem", "Candidates", "Selection", "Justification"]
W1 = [1.8, 4.6, 5.2, 2.8, 12.0]
W2 = [7.0, 18.0]                          # cm, page 2

# ---- page 2 text: edit so it matches the real history --------------------
MEMBERS = [
 ("Laiba Basharat, 24I-2041, Section B",
  "Data: cases, crates, locations, roads and waves sheets; traps 46 to 49; variety rules. "
  "Validator: V1-V4, V8, V2b, V7a, V7b, variety; tests for case 14-04. Approach note part 3. "
  "Proposal rows G to I. Iteration 2: modules G, H, I."),
 ("Anamta Tariq, 24I-0103, Section B",
  "Data: windows, incidents, sites and tour, pipeline_dims, drum_prices, claims (commits under the "
  "git name hp). Validator: V5a, V6a, test runner, validation_report.txt. Approach notes parts 1 and 4. "
  "Proposal rows A to C and the proposal document. Iteration 2: modules A, B, C."),
 ("Imtishal Haq, 24I-2556, Section B",
  "Data: radio_log, radio_patterns, radio_reports, sensors, safety, rations. Validator: V5b, V6b; "
  "tests for case 14-07. Approach note part 2 and the assembly of the note. Proposal rows D to F. "
  "README and requirements.txt. Iteration 2: modules D, E, F."),
]

def parse_rows():
    rows = {}
    files = ["docs/proposal_rows_short.md"] if os.path.exists("docs/proposal_rows_short.md") else sorted(glob.glob("docs/proposal_rows_*.md"))
    for f in files:
        for line in open(f, encoding="utf-8"):
            if line.startswith("## Notes"): break
            if not line.startswith("|"): continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 5 or cells[0] in ("Module",) or set(cells[0]) <= set("-: "):
                continue
            rows[cells[0][0]] = cells        # key = module letter
    missing = [c for c in "ABCDEFGHI" if c not in rows]
    if missing: sys.exit(f"Missing module rows: {missing}. Pull commits 20-22 first.")
    return [rows[c] for c in "ABCDEFGHI"]

def shade(cell, color="D9D9D9"):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcPr.append(s)

def table(doc, head, rows, widths):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"; t.autofit = False
    def fill(cells, texts, bold=False):
        for c, txt, w in zip(cells, texts, widths):
            c.width = Cm(w); p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
            r = p.add_run(txt); r.font.size = Pt(FONT_PT); r.bold = bold
    fill(t.rows[0].cells, head, True)
    for c in t.rows[0].cells: shade(c)
    for r in rows: fill(t.add_row().cells, r)
    return t

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(FONT_PT)
sec = doc.sections[0]; sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(0.9))
total = 29.7 - 1.8
W1 = [w * total / sum(W1) for w in W1]; W2 = [w * total / sum(W2) for w in W2]

table(doc, HEAD, parse_rows(), W1)
doc.add_page_break()
table(doc, ["Member", "Contribution"], MEMBERS, W2)
# the page break paragraph must not create a 3rd page: keep it tiny
for p in doc.paragraphs:
    p.paragraph_format.space_after = Pt(0)
    for r in p.runs: r.font.size = Pt(1)

os.makedirs("docs", exist_ok=True)
doc.save("docs/proposal_source.docx")
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", ".", "docs/proposal_source.docx"], check=True)
os.replace("proposal_source.pdf", "proposal.pdf")
from pypdf import PdfReader
print("pages:", len(PdfReader("proposal.pdf").pages), "(must be 2)")
