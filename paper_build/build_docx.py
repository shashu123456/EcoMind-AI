#!/usr/bin/env python3
"""Typeset the EcoMind AI manuscript into the IJEDR/IEEE template layout."""
import pathlib
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "paper_build" / "paper_final.txt"
OUT = ROOT / "EcoMind_AI_IJEDR_Paper.docx"

FIGS = {
    1: ROOT / "paper_build" / "figures_new" / "fig1_workflow.png",
    2: ROOT / "paper_build" / "figures_new" / "fig2_architecture.png",
    3: ROOT / "paper_build" / "figures_new" / "fig3_pipeline.png",
    4: ROOT / "paper_build" / "figures_new" / "fig4_episodes.png",
    5: ROOT / "paper_build" / "figures_new" / "fig5_by_meter.png",
    6: ROOT / "paper_build" / "figures_new" / "fig6_stages.png",
}

COLS = 2
COL_W = 3.525      # width of one text column, inches
TEXT_W = 7.25      # full text width for the current page setup
FIG_W = 6.5

# --------------------------------------------------------------------------- #
# low level helpers
# --------------------------------------------------------------------------- #


def insert_ordered(parent, child, after_tags=(), before_tags=()):
    """Insert child respecting the OOXML element order."""
    for tag in before_tags:
        found = parent.find(qn(tag))
        if found is not None:
            found.addprevious(child)
            return child
    for tag in reversed(after_tags):
        found = parent.find(qn(tag))
        if found is not None:
            found.addnext(child)
            return child
    parent.append(child)
    return child


def set_cols(section, n, space_twips=288):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:cols")):
        sectPr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), str(space_twips))
    if n > 1:
        cols.set(qn("w:equalWidth"), "1")
    insert_ordered(
        sectPr,
        cols,
        before_tags=(
            "w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
            "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
            "w:printerSettings", "w:sectPrChange",
        ),
    )


def set_rule(paragraph, size=6, space=1):
    pPr = paragraph._p.get_or_add_pPr()
    for old in pPr.findall(qn("w:pBdr")):
        pPr.remove(old)
    bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), str(space))
    bottom.set(qn("w:color"), "000000")
    bdr.append(bottom)
    insert_ordered(
        pPr, bdr,
        before_tags=("w:shd", "w:tabs", "w:suppressAutoHyphens", "w:kinsoku",
                     "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
                     "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                     "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
                     "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
                     "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl",
                     "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr"),
    )


def tc_borders(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(old)
    bdr = OxmlElement("w:tcBorders")
    for edge, spec in (("top", top), ("bottom", bottom)):
        if spec is None:
            continue
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(spec))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "000000")
        bdr.append(e)
    insert_ordered(
        tcPr, bdr,
        before_tags=("w:shd", "w:noWrap", "w:tcMar", "w:textDirection",
                     "w:tcFitText", "w:vAlign", "w:hideMark"),
    )


def set_table_widths(table, widths):
    table.autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(sum(widths) * 1440)))
    tw.set(qn("w:type"), "dxa")
    insert_ordered(tblPr, tw, before_tags=("w:jc", "w:tblCellSpacing", "w:tblInd",
                                           "w:tblBorders", "w:shd", "w:tblLayout",
                                           "w:tblCellMar", "w:tblLook"))
    grid = tbl.find(qn("w:tblGrid"))
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 1440)))
    for row in table.rows:
        for cell, w in zip(row.cells, widths):
            cell.width = Inches(w)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


# --------------------------------------------------------------------------- #
# run markup
# --------------------------------------------------------------------------- #

CO2 = re.compile(r"(CO)2(?!\d)")


def add_text(p, text, size=10, bold=False, italic=False, caps=None):
    """Add plain text, applying subscript to the 2 in CO2."""
    pos = 0
    for m in CO2.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
            if caps:
                r.font.small_caps = True
        r = p.add_run("CO")
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r2 = p.add_run("2")
        r2.font.size = Pt(size)
        r2.bold = bold
        r2.italic = italic
        r2.font.subscript = True
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if caps:
            r.font.small_caps = True


def add_segments(p, segments, size=10):
    """segments: list of (text, flags) with flags in b, i, bi, sub."""
    for text, flags in segments:
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
        if "b" in flags:
            r.bold = True
        if "i" in flags:
            r.italic = True
        if "sub" in flags:
            r.font.subscript = True
        if "sup" in flags:
            r.font.superscript = True


def add_body(p, text):
    """Body text with the baseline symbols typeset as italic subscripts."""
    for part in re.split(r"(b_how|b_hod)", text):
        if part in ("b_how", "b_hod"):
            r = p.add_run("b")
            r.font.size = Pt(10)
            r.italic = True
            s = p.add_run(part[2:])
            s.font.size = Pt(10)
            s.italic = True
            s.font.subscript = True
        elif part:
            add_text(p, part, size=10)


def new_para(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=10, space_before=0,
             space_after=0, first_indent=None, left_indent=None, keep_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    p.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.0
    if first_indent is not None:
        pf.first_line_indent = Inches(first_indent)
    if left_indent is not None:
        pf.left_indent = Inches(left_indent)
    pf.keep_with_next = keep_next
    return p


# --------------------------------------------------------------------------- #
# document skeleton
# --------------------------------------------------------------------------- #


def build_skeleton(doc):
    side = 1.0 if COLS == 1 else 0.625
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), "Times New Roman")
    pf = st.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0

    sec = doc.sections[0]
    if COLS == 1:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(1.0)
        sec.bottom_margin = Inches(1.0)
    else:
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11)
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(side)
    sec.right_margin = Inches(side)
    sec.header_distance = Inches(0.5)
    sec.footer_distance = Inches(0.5)
    set_cols(sec, 1)


def begin_full(doc):
    if COLS == 1:
        return None
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    set_cols(sec, 1)
    p = doc.paragraphs[-1]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    for r in p.runs:
        r.font.size = Pt(1)
    return sec


def end_full(doc):
    if COLS == 1:
        return None
    sec = doc.add_section(WD_SECTION.CONTINUOUS)
    set_cols(sec, 2)
    p = doc.paragraphs[-1]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    for r in p.runs:
        r.font.size = Pt(1)
    return sec


# --------------------------------------------------------------------------- #
# equations
# --------------------------------------------------------------------------- #

EQUATIONS = {
    1: [[("S", "i"), (" = 0.50 ", ""), ("R", "i"), ("2", "i sup"), ("n", "i sub"),
         (" + 0.35 ", ""), ("RMSE", "i"), ("n", "i sub"),
         (" + 0.15 ", ""), ("Speed", "i"), ("n", "i sub")]],
    2: [[("b", "i"), ("(", "i"), ("m, h", "i"), (") = ", ""),
         ("w", "i"), (" · ", ""), ("b", "i"), ("how", "sub"), ("(", "i"),
         ("m, h", "i"), (") + (1 − ", ""), ("w", "i"), (") · ", ""),
         ("b", "i"), ("hod", "sub"), ("(", "i"), ("m, h", "i"), ("),", "")],
        [("w", "i"), (" = ", ""), ("n", "i"), ("/(", ""), ("n", "i"),
         (" + 4)", "")]],
    3: [[("s", "i"), ("(", "i"), ("m", "i"), (") = max(0.6745 · MAD(", ""),
         ("r", "i"), ("m", "sub"), ("), 0.05)", "")]],
    4: [[("score", "i"), (" = clip[(", ""), ("z̄", "i"),
         ("/10) · (0.75 + 0.25 · min(1,(", ""), ("k", "i"),
         (" − 1)/24)), 0, 1]", "")]],
}

def set_cell_margins(table, left=0.02, right=0.02):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblCellMar")):
        tblPr.remove(old)
    mar = OxmlElement("w:tblCellMar")
    for tag, val in (("w:top", 0), ("w:left", int(left * 1440)),
                     ("w:bottom", 0), ("w:right", int(right * 1440))):
        e = OxmlElement(tag)
        e.set(qn("w:w"), str(val))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    insert_ordered(tblPr, mar, before_tags=("w:tblLook",))


def add_equation(doc, number):
    table = doc.add_table(rows=1, cols=2)
    table.autofit = False
    set_table_widths(table, [COL_W - 0.30, 0.30])
    set_cell_margins(table)
    no_split(table.rows[0])
    left, right = table.cell(0, 0), table.cell(0, 1)
    left.text = ""
    right.text = ""
    p = left.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(5)
    for i, line in enumerate(EQUATIONS[number]):
        if i:
            p.add_run().add_break()
        add_segments(p, line, size=9)
    q = right.paragraphs[0]
    q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    q.paragraph_format.space_before = Pt(5)
    q.paragraph_format.space_after = Pt(5)
    r = q.add_run(f"({number})")
    r.font.size = Pt(10)


# --------------------------------------------------------------------------- #
# figures / tables / captions
# --------------------------------------------------------------------------- #


def add_figure(doc, number):
    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8,
                 space_after=2, keep_next=True)
    p.add_run().add_picture(str(FIGS[number]), width=Inches(FIG_W))


def add_figure_caption(doc, number, caption):
    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=10)
    r = p.add_run(f"Fig. {number}. ")
    r.font.size = Pt(8)
    r.bold = False
    add_text(p, caption, size=8)


TABLE_LAYOUT = {
    1: ([0.95, 1.35, 4.6], ["l", "l", "l"], True),
    2: ([0.8, 0.62, 0.68, 0.6, 0.52, 0.5], ["l", "c", "c", "c", "c", "c"], False),
    3: ([0.72, 0.72, 0.72, 0.6, 0.765], ["l", "c", "c", "c", "l"], False),
    4: ([1.0, 0.7, 0.65, 0.6, 0.575], ["l", "c", "c", "c", "c"], False),
    5: ([0.8, 3.2, 1.9], ["l", "l", "l"], True),
}


def add_table_caption(doc, label, title):
    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8,
                 space_after=3, keep_next=True)
    r = p.add_run(label)
    r.font.size = Pt(8)
    r.font.small_caps = True
    r.bold = False
    p.add_run().add_break()
    r = p.add_run(title)
    r.font.size = Pt(8)
    r.font.small_caps = True


def add_table(doc, number, header, rows):
    widths, aligns, _full = TABLE_LAYOUT[number]
    total = sum(widths)
    target = TEXT_W if (COLS == 1 or TABLE_LAYOUT[number][2]) else COL_W
    widths = [w * (target / total) for w in widths]
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(table, widths)

    data = [header] + rows
    for ri, row_vals in enumerate(data):
        row = table.rows[ri]
        no_split(row)
        for ci, value in enumerate(row_vals):
            cell = row.cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            al = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER}[aligns[ci]]
            p.alignment = al
            pf = p.paragraph_format
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            pf.line_spacing = 1.0
            bold = ri == 0
            add_text(p, value, size=8, bold=bold)
            top = 8 if ri == 0 else None
            bottom = 4 if ri == 0 else None
            if ri == len(data) - 1:
                bottom = 8
            tc_borders(cell, top=top, bottom=bottom)
    return table


# --------------------------------------------------------------------------- #
# parser
# --------------------------------------------------------------------------- #

EXTRA_REF = ("[17] EcoMind AI source repository and measurement records. "
             "GitHub repository, 2026. [Repository URL and access date to be "
             "supplied by the authors.]")

ROMAN_HEAD = re.compile(r"^([IVX]+)\.\s+(.+)$")
SUBHEAD = re.compile(r"^\*\*(_.+_)\*\*$")
TAB_CAP = re.compile(r"^\*\*(TABLE [IVX]+)\.\s*(.+)\*\*$")
FIG_CAP = re.compile(r"^\*\*(Fig\. (\d)\.)\s*(.*?)\*\*$")
FIG_IMG = re.compile(r"^!\[\]\(<IMAGE>\)$")
REF = re.compile(r"^\[(\d+)\]\s*(.*)$")


def parse():
    text = SRC.read_text(encoding="utf-8")
    lines = [l.rstrip() for l in text.splitlines()]
    title = lines[0].strip()
    authors = lines[2].strip()
    dept = lines[4].strip()
    emails = lines[6].strip()
    return lines[8:], title, authors, dept, emails


def build(cols=2, out_path=None):
    global COLS, COL_W, TEXT_W, FIG_W
    COLS = cols
    if cols == 1:
        TEXT_W = 6.27
        COL_W = TEXT_W
        FIG_W = 6.0
    else:
        TEXT_W = 7.25
        COL_W = 3.525
        FIG_W = 6.5
    body, title, authors, dept, emails = parse()
    doc = Document()
    build_skeleton(doc)
    cp = doc.core_properties
    cp.title = title
    cp.author = "Shashank Gowda N C; Mohith Gowda H; Kushal Gowda G; Bindushree B M"
    cp.subject = "IJEDR manuscript"
    cp.keywords = ("energy analytics; electricity meters; anomaly detection; "
                   "load forecasting; data quality; decision support")

    # ---------------- title block (single column) ----------------
    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=8, space_after=16)
    r = p.add_run(title)
    r.font.size = Pt(24)

    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=4)
    names = ["Shashank Gowda N C", "Mohith Gowda H", "Kushal Gowda G", "Bindushree B M"]
    for i, name in enumerate(names):
        r = p.add_run(name)
        r.font.size = Pt(11)
        s = p.add_run(str(i + 1))
        s.font.size = Pt(11)
        s.font.superscript = True
        if i < len(names) - 1:
            r = p.add_run(", ")
            r.font.size = Pt(11)

    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=0)
    s = p.add_run("1,2,3,4")
    s.font.size = Pt(10)
    s.font.superscript = True
    r = p.add_run(" ")
    r.font.size = Pt(10)
    r = p.add_run(dept)
    r.font.size = Pt(10)

    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=6)
    for i, mail in enumerate(emails.split()):
        prefix = ""
        if mail[0].isdigit():
            prefix = mail[0]
            mail = mail[1:]
        if prefix:
            s = p.add_run(prefix)
            s.font.size = Pt(8.5)
            s.font.superscript = True
        r = p.add_run(mail)
        r.font.size = Pt(8.5)
        if i < 3:
            r = p.add_run("   ")
            r.font.size = Pt(8.5)

    rule = new_para(doc, space_before=2, space_after=8)
    set_rule(rule)

    # ---------------- abstract & index terms ----------------
    abstract = None
    index_terms = None
    rest = []
    for line in body:
        s = line.strip()
        if not s:
            continue
        if s.startswith("**Abstract"):
            abstract = re.sub(r"^\*\*Abstract[—–-]\*\*", "", s).strip()
            continue
        if s.startswith("**Index Terms"):
            index_terms = re.sub(r"^\*\*Index Terms[—–-]\*\*", "", s).strip()
            continue
        rest.append(s)

    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6,
                 first_indent=0.2)
    r = p.add_run("Abstract—")
    r.font.size = Pt(9)
    r.bold = True
    r.italic = True
    add_text(p, abstract, size=9, bold=False)

    p = new_para(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=6,
                 first_indent=0.2)
    r = p.add_run("Index Terms—")
    r.font.size = Pt(9)
    r.bold = True
    r.italic = True
    add_text(p, index_terms, size=9, bold=False)

    rule = new_para(doc, space_before=2, space_after=6)
    set_rule(rule)

    # ---------------- two column body ----------------
    end_full(doc)  # first continuous break: switches flow to two columns

    i = 0
    seen_figs = 0
    seen_tabs = 0
    while i < len(rest):
        s = rest[i]
        if s == "h>":
            i += 1
            continue

        m = FIG_IMG.match(s)
        if m:
            seen_figs += 1
            begin_full(doc)
            add_figure(doc, seen_figs)
            i += 1
            if i < len(rest):
                cm = FIG_CAP.match(rest[i])
                if cm:
                    add_figure_caption(doc, int(cm.group(2)), cm.group(3).strip())
                    i += 1
            end_full(doc)
            continue

        m = FIG_CAP.match(s)
        if m:
            add_figure_caption(doc, int(m.group(2)), m.group(3).strip())
            i += 1
            continue

        m = TAB_CAP.match(s)
        if m:
            seen_tabs += 1
            label = m.group(1)
            tname = m.group(2).strip()
            full = TABLE_LAYOUT[seen_tabs][2]
            if full:
                begin_full(doc)
            add_table_caption(doc, label, tname)
            # collect markdown table rows that follow
            rows = []
            header = None
            i += 1
            while i < len(rest):
                row = rest[i]
                if row == "h>":
                    i += 1
                    continue
                if not row.startswith("|"):
                    break
                cells = [c.strip().replace("**", "") for c in row.strip("|").split("|")]
                if set("".join(cells).replace("-", "").strip()) == set():
                    i += 1
                    continue
                if header is None:
                    header = cells
                else:
                    rows.append(cells)
                i += 1
            add_table(doc, seen_tabs, header, rows)
            spacer = new_para(doc, space_before=0, space_after=8)
            spacer.paragraph_format.line_spacing = 1.0
            if full:
                end_full(doc)
            continue

        m = SUBHEAD.match(s)
        if m:
            txt = m.group(1).strip("_")
            p = new_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8,
                         space_after=2, keep_next=True)
            r = p.add_run(txt)
            r.font.size = Pt(10)
            r.italic = True
            i += 1
            continue

        if s.startswith("**") and s.endswith("**") and not s.startswith("**_"):
            inner = s[2:-2].strip()
            if inner == "REFERENCES" or ROMAN_HEAD.match(inner):
                p = new_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10,
                             space_after=4, keep_next=True)
                r = p.add_run(inner)
                r.font.size = Pt(10)
                r.font.small_caps = True
                i += 1
                continue

        m = REF.match(s)
        if m:
            p = new_para(doc, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0,
                         space_after=2, left_indent=0.22)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            r = p.add_run(f"[{m.group(1)}] ")
            r.font.size = Pt(8)
            add_text(p, m.group(2), size=8)
            i += 1
            continue

        # equation?
        eq = re.match(r"^(.+?)\s*\((\d)\)\s*$", s)
        if eq and "=" in eq.group(1) and int(eq.group(2)) in EQUATIONS:
            add_equation(doc, int(eq.group(2)))
            i += 1
            continue

        # plain body paragraph
        p = new_para(doc, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0,
                     space_after=0, first_indent=0.2)
        add_body(p, s.replace("not a accuracy claim", "not an accuracy claim"))
        i += 1

    target = pathlib.Path(out_path) if out_path else OUT
    doc.save(target)
    print("saved", target, "figures:", seen_figs, "tables:", seen_tabs)


if __name__ == "__main__":
    argc = len(sys.argv)
    cols = int(sys.argv[1]) if argc > 1 else 2
    out = sys.argv[2] if argc > 2 else str(OUT)
    build(cols, out)
    sys.exit(0)
