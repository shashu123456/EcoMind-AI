"""Build the EcoMind AI project report in the format of the VTU reference report.

The script renders one .docx from the content files, measures it with a PDF
conversion and rebuilds it so the contents pages carry real page numbers.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor

HERE = Path(__file__).parent
FIG = HERE / "figures"
SHOT = HERE / "shots"


def shot_path(name):
    for ext in (".jpg", ".png"):
        candidate = SHOT / f"{name}{ext}"
        if candidate.exists():
            return candidate
    raise FileNotFoundError(name)
OUT = HERE / "EcoMind_AI_Report.docx"

TITLE = ("ECOMIND AI: A TRACEABLE ENERGY ANALYTICS PLATFORM FOR DATA "
         "QUALITY, ANOMALY DETECTION, FORECASTING AND DECISION SUPPORT")
SHORT_TITLE = "EcoMind AI: A Traceable Energy Analytics Platform"
COLLEGE = "EAST WEST INSTITUTE OF TECHNOLOGY"
COLLEGE_SUB = "(An Autonomous Institute under VTU, Belagavi, Karnataka)"
ADDRESS = "Off Magadi Main Road, Bengaluru, Karnataka \u2014 560091"
DEPT = ("Department of Computer Science and Engineering\n"
        "(IoT and Cyber Security including Blockchain Technology)")
DEPT_LINE = "Dept. of CSE (IoT & CyS incl. BCT)"
YEAR = "2026-2027"
GUIDE = "Prof. BHARATH KRISHNA"
HOD = "Dr. Venkatesha G"
PRINCIPAL = "Dr. Nagaraj G. Cholli"
COORDINATOR = "Sriranjani S"

STUDENTS = [
    ("BINDUSHREE B M", "1EW23IC011"),
    ("KUSHAL GOWDA G", "1EW23IC020"),
    ("MOHITH GOWDA H", "1EW23IC027"),
    ("SHASHANK GOWDA N C", "1EW23IC041"),
]

# ---------------------------------------------------------------- tables ----

TABLES = {
    "hardware": (
        ["Component", "Minimum requirement", "Used for the evaluation"],
        [
            ["Processor", "4-core x86-64, 2.4 GHz", "Intel Core i5, 8 cores"],
            ["Memory", "8 GB RAM", "16 GB DDR4"],
            ["Storage", "10 GB free", "512 GB SSD"],
            ["Display", "1366 \u00d7 768", "1920 \u00d7 1080 monitor"],
            ["Input devices", "Keyboard and mouse", "Keyboard and mouse"],
            ["Network", "Local access; internet for installing dependencies",
             "Local loopback access"],
        ],
        [1.3, 2.5, 2.4],
    ),
    "software": (
        ["Software component", "Requirement"],
        [
            ["Operating system", "Windows 11 or Linux (Ubuntu 22.04)"],
            ["Backend language", "Python 3.11"],
            ["Backend framework", "FastAPI with SQLAlchemy"],
            ["Database", "SQLite in write-ahead-log (WAL) mode"],
            ["Data processing", "Pandas 2.2"],
            ["Machine learning", "scikit-learn 1.5 and XGBoost 2.1"],
            ["Frontend", "React 19 and TypeScript 5.6 (Vite 6)"],
            ["Charts and state", "Recharts and TanStack Query"],
            ["Authentication", "JSON Web Tokens (HS256) and bcrypt"],
            ["Streaming", "Server-sent events (SSE)"],
            ["Report export", "python-docx 1.2 and LibreOffice"],
            ["Browser", "Any modern browser (Chrome, Edge, Firefox)"],
        ],
        [2.0, 4.2],
    ),
    "severity": (
        ["Severity", "Episode score", "Excess energy", "Response"],
        [
            ["Critical", "\u2265 0.90", "1.73 GWh", "Dispatch within the day"],
            ["High", "0.75 \u2013 0.89", "12.15 GWh", "Review within the shift"],
            ["Moderate", "0.60 \u2013 0.74", "0.42 GWh", "Watch for repetition"],
            ["Low", "< 0.60", "0.86 GWh", "Log only"],
        ],
        [1.1, 1.3, 1.4, 2.4],
    ),
    "quality": (
        ["Dimension", "Rule applied", "Evidence in the reference run", "Score"],
        [
            ["Completeness", "No blank cells in required columns",
             "1,183 of 3,314,598 cells empty (0.04%)", "100.0"],
            ["Validity", "Values within semantic bounds; identifiers present",
             "1,177,870 values checked, none out of bounds", "100.0"],
            ["Consistency", "No duplicate rows; timestamps monotonic per meter",
             "27 duplicate rows and 27 order violations (0.0001)", "100.0"],
            ["Timeliness", "Median interval 3,600 s; no missed interval",
             "0 intervals missed across nine meters", "100.0"],
            ["Accuracy", "Voltage within tolerance; no constant column",
             "Rule not triggered on this export", "100.0"],
            ["Overall", "Five equally weighted dimensions",
             "One failing rule reported beside the score", "99.8"],
        ],
        [1.0, 2.2, 2.4, 0.6],
    ),
    "reasons": (
        ["Reason code", "Condition that triggers it", "Recovery"],
        [
            ["Extreme spike", "Mean z \u2265 6, at most two readings, peak \u2265 4\u00d7 baseline", "0.10"],
            ["Sustained overuse", "Three or more consecutive flagged readings", "0.70"],
            ["Night usage", "Episode falls between 22:00 and 05:59", "0.55"],
            ["Weekend anomaly", "Episode falls on a Saturday or Sunday", "0.40"],
            ["Equipment failure", "Meter below 2% of typical for six hours or more", "0.00"],
            ["Meter drift", "Slow monotonic rise across successive weeks", "0.00"],
            ["Wrong room mapping", "Identifier does not match the meter register", "0.00"],
        ],
        [1.5, 3.9, 0.8],
    ),
    "tariff": (
        ["Energy band", "Time window", "Rate"],
        [
            ["Peak", "09:00 \u2013 21:59", "Rs. 0.28/kWh"],
            ["Shoulder", "22:00 \u2013 23:59", "Rs. 0.17/kWh"],
            ["Off-peak", "00:00 \u2013 08:59", "Rs. 0.09/kWh"],
            ["Carbon factor", "All hours", "0.5 kg CO\u2082/kWh"],
        ],
        [1.8, 2.4, 2.0],
    ),
    "devenv": (
        ["Tool", "Version", "Purpose"],
        [
            ["Operating system", "Windows 11", "Development and test host"],
            ["Python", "3.11", "Backend runtime"],
            ["FastAPI / SQLAlchemy", "0.115 / 2.0", "API and object mapping"],
            ["SQLite", "3.45", "Storage in WAL mode"],
            ["pandas / scikit-learn", "2.2 / 1.5", "Preparation and models"],
            ["Node.js / npm", "20 / 11", "Frontend toolchain"],
            ["React / TypeScript / Vite", "19 / 5.6 / 6.0", "Single-page interface"],
            ["pytest", "8.3", "Backend test suite"],
            ["Playwright", "1.49", "Interface snapshots"],
            ["Git / GitHub Actions", "-", "Version control and CI"],
        ],
        [1.9, 1.5, 2.8],
    ),
    "testenv": (
        ["Item", "Value"],
        [
            ["Machine", "Single laptop, 8 cores, 16 GB RAM"],
            ["Operating system", "Windows 11, Python 3.11"],
            ["Deployment", "Self-hosted launcher, loopback only"],
            ["Dataset", "UCI Electricity Load Diagrams export, nine meters"],
            ["Rows imported", "236,757"],
            ["Rows scanned by the detector", "235,574"],
            ["Meters / buildings", "9 / 9"],
            ["Quality score", "99.8"],
        ],
        [2.4, 3.8],
    ),
    "testcases": (
        ["ID", "Test case", "Expected result", "Status"],
        [
            ["TC01", "Import a CSV or XLSX hourly export",
             "Dataset registered and source row count preserved", "Pass"],
            ["TC02", "Start a decision stage before preparation completes",
             "Request refused by the backend", "Pass"],
            ["TC03", "Run schema discovery", "Each column assigned a role with evidence", "Pass"],
            ["TC04", "Run data quality on data containing duplicates",
             "Duplicate and non-monotonic rows reported", "Pass"],
            ["TC05", "Transform the data", "Fitted on the training portion only", "Pass"],
            ["TC06", "Run the model race",
             "Six candidates ranked; near-tie flagged at margin \u2264 0.02", "Pass"],
            ["TC07", "Run anomaly detection",
             "Only positive residuals flagged; flags merged into episodes", "Pass"],
            ["TC08", "Assign reason codes", "One reason code per episode by ordered rules", "Pass"],
            ["TC09", "Meter reads below 2% for six hours",
             "Equipment failure with zero excess energy", "Pass"],
            ["TC10", "Forecast with a missing stored model",
             "Model refitted and the run marked as retrained", "Pass"],
            ["TC11", "Price an anomaly, a forecast and an action",
             "Same tariff and carbon model applied", "Pass"],
            ["TC12", "Generate actions",
             "Recovery fractions applied; payback classified", "Pass"],
            ["TC13", "Export a stored report", "File produced in the chosen format", "Pass"],
        ],
        [0.6, 2.1, 2.9, 0.6],
    ),
    "modelrace": (
        ["Model", "R\u00b2", "RMSE (kWh)", "MAE (kWh)", "Train (s)", "Composite", "Rank"],
        [
            ["Linear regression", "0.0779", "1,015.27", "364.91", "0.059", "1.000", "1"],
            ["Ridge regression", "0.0779", "1,015.27", "364.91", "0.401", "0.998", "2"],
            ["Gradient boosting", "\u22120.1034", "1,110.57", "398.04", "22.917", "0.558", "3"],
            ["Extra trees", "\u22120.3399", "1,223.81", "401.03", "13.489", "0.176", "4"],
            ["XGBoost", "\u22120.3824", "1,243.10", "504.94", "5.230", "0.138", "5"],
            ["Random forest", "\u22120.3891", "1,246.08", "485.32", "33.088", "0.000", "6"],
        ],
        [1.7, 0.9, 1.0, 1.0, 0.9, 0.9, 0.5],
    ),
    "forecast": (
        ["Horizon", "Energy", "Energy cost", "Carbon"],
        [
            ["24 hours", "117.1 MWh", "Rs. 23,402", "58.6 t CO\u2082"],
            ["7 days", "802.3 MWh", "Rs. 153,649", "401.2 t CO\u2082"],
            ["30 days", "3.45 GWh", "Rs. 661,700", "1,723.1 t CO\u2082"],
            ["12 months", "42.77 GWh", "Not stated", "21,386.9 t CO\u2082"],
        ],
        [1.5, 1.5, 1.7, 1.5],
    ),
    "actions": (
        ["Meter", "Saving (kWh)", "Saving (Rs.)", "Payback", "Confidence"],
        [
            ["BLDG-009-MTR", "968,917", "193,783", "0.8 months", "0.82"],
            ["BLDG-001-MTR", "481,226", "96,245", "1.7 months", "0.82"],
            ["BLDG-004-MTR", "371,980", "74,396", "2.2 months", "0.82"],
            ["BLDG-008-MTR", "265,461", "53,092", "3.1 months", "0.82"],
        ],
        [1.8, 1.3, 1.2, 1.2, 0.9],
    ),
    "traceability": (
        ["Stage", "Value reported", "Evidence stored with the run"],
        [
            ["Baseline", "Expected 2,493.3 kWh",
             "Hour-of-week and hour-of-day medians, baseline version 6"],
            ["Observation", "Actual 33,524.6 kWh",
             "25 readings, 06:00 on 1 May 2014 to 06:00 on 2 May 2014"],
            ["Anomaly", "Excess 31,031.2 kWh, 13.45\u00d7 baseline",
             "25-reading sustained-overuse episode, critical band"],
            ["Economics", "Rs. 6,057.3 and 15.5 t CO\u2082",
             "13 peak, 2 shoulder and 10 off-peak readings at the stored tariff"],
            ["Action", "968,917 kWh and Rs. 193,783",
             "0.70 recovery fraction over the grouped BLDG-009 episodes"],
            ["Report", "Same values, no retyping", "Read from the stored snapshots"],
        ],
        [1.1, 2.0, 3.1],
    ),
    "metrics": (
        ["Metric", "Description"],
        [
        ["R\u00b2", "Share of the variance in the held-out period explained by the model"],
            ["RMSE", "Root of the mean squared error, in kWh"],
            ["MAE", "Mean of the absolute errors, in kWh"],
            ["MAPE", "Mean absolute error as a percentage of the actual value"],
            ["Episodes", "Count of merged anomaly episodes after classification"],
            ["Runtime", "Duration of each stage, in seconds"],
        ],
        [1.4, 4.8],
    ),
}

# ------------------------------------------------------------- equations ----

EQUATIONS = {
    "composite": ("S = 0.50 R\u00b2\u2099 + 0.35 RMSE\u2099 + 0.15 Speed\u2099"),
    "baseline": ("B(m,h) = w \u00b7 median{x : meter m, hour-of-week h} + (1 \u2212 w) \u00b7 B\u2091(m,d)"),
    "scale": ("s(m) = max(0.6745 \u00b7 median\u1d62 |x\u1d62 \u2212 B\u1d62|, 0.05)"),
    "score": ("\u03c3\u2091 = 0.60 \u00b7 min(1, z\u0304 / 10) + 0.40 \u00b7 min(1, k / 24)"),
    "r2": ("R\u00b2 = 1 \u2212 \u03a3(y\u1d62 \u2212 \u0177\u1d62)\u00b2 / \u03a3(y\u1d62 \u2212 \u0233)\u00b2"),
    "rmse": ("RMSE = \u221a( (1/N) \u03a3(y\u1d62 \u2212 \u0177\u1d62)\u00b2 )"),
    "mae": ("MAE = (1/N) \u03a3 |y\u1d62 \u2212 \u0177\u1d62|"),
    "mape": ("MAPE = (100% / N) \u03a3 |(y\u1d62 \u2212 \u0177\u1d62) / y\u1d62|"),
}

# --------------------------------------------------------------- content ----

CONTENT_FILES = [
    "content_ch1_2.txt",
    "content_ch2.txt",
    "content_ch3_6.txt",
    "content_ch7_8.txt",
    "content_ch9_10.txt",
]

BIBLIOGRAPHY = [
    "J. Granderson, M. A. Piette, and G. Ghatikar, \u201cBuilding energy information systems: User case studies,\u201d Energy Efficiency, vol. 4, pp. 17\u201330, 2011.",
    "H. X. Zhao and F. Magoul\u00e8s, \u201cA review on the prediction of building energy consumption,\u201d Renewable and Sustainable Energy Reviews, vol. 16, no. 6, pp. 3586\u20133592, 2012.",
    "K. Amasyali and N. M. El-Gohary, \u201cA review of data-driven building energy consumption prediction studies,\u201d Renewable and Sustainable Energy Reviews, vol. 81, pp. 1192\u20131205, 2018.",
    "C. Deb, F. Zhang, J. Yang, S. E. Lee, and K. W. Shah, \u201cA review on time series forecasting techniques for building energy consumption,\u201d Renewable and Sustainable Energy Reviews, vol. 74, pp. 902\u2013924, 2017.",
    "V. J. Hodge and J. Austin, \u201cA survey of outlier detection methodologies,\u201d Artificial Intelligence Review, vol. 22, pp. 85\u2013126, 2004.",
    "P. J. Rousseeuw and C. Croux, \u201cAlternatives to the median absolute deviation,\u201d Journal of the American Statistical Association, vol. 88, no. 424, pp. 1273\u20131283, 1993.",
    "F. T. Liu, K. M. Ting, and Z. H. Zhou, \u201cIsolation forest,\u201d in Proc. 8th IEEE International Conference on Data Mining, 2008, pp. 413\u2013422.",
    "N. Zangrando, P. Fraternali, M. Petri, N. O. Pinciroli Vago, and S. L. Herrera Gonz\u00e1lez, \u201cAnomaly detection in quasi-periodic energy consumption data series: A comparison of algorithms,\u201d Energy Informatics, vol. 5, no. S4, Art. no. 62, 2022.",
    "S. S. Koduru, V. S. P. Machina, and S. Madichetty, \u201cA review on forecasting models and anomaly detection for household energy consumption,\u201d in Proc. IEEE SMARTGENCON, 2022, pp. 1\u20136.",
    "R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. Melbourne, Australia: OTexts, 2021.",
    "S. Taylor and B. Letham, \u201cForecasting at scale,\u201d PeerJ Computer Science, vol. 4, Art. no. e150, 2018.",
    "R. Y. Wang and D. M. Strong, \u201cBeyond accuracy: What data quality means to data consumers,\u201d Journal of Management Information Systems, vol. 12, no. 4, pp. 5\u201333, 1996.",
    "A. Trindade, ElectricityLoadDiagrams20112014. UCI Machine Learning Repository, 2015, doi: 10.24432/C58C86.",
    "C. Miller et al., \u201cThe Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition,\u201d Scientific Data, vol. 7, Art. no. 368, 2020.",
    "EcoMind-AI project repository and measurement records, GitHub, 2026. [Online]. Available: https://github.com/shashu123456/EcoMind-AI",
    "W. McKinney, \u201cData structures for statistical computing in Python,\u201d in Proc. 9th Python in Science Conference, 2010, pp. 51\u201356.",
    "F. Pedregosa et al., \u201cScikit-learn: Machine learning in Python,\u201d Journal of Machine Learning Research, vol. 12, pp. 2825\u20132830, 2011.",
]

CODE = {
    "baseline": [
        'def _blend(how_value, how_n, hod_value) -> float:',
        '    """Trust the fine profile in proportion to the evidence behind it."""',
        '    if how_value is None or (isinstance(how_value, float) and np.isnan(how_value)):',
        '        return float(hod_value)',
        '    if hod_value is None or (isinstance(hod_value, float) and np.isnan(hod_value)):',
        '        return float(how_value)',
        '    weight = min(float(how_n or 0), 8.0) / (min(float(how_n or 0), 8.0) + 4.0)',
        '    return weight * float(how_value) + (1.0 - weight) * float(hod_value)',
        '',
        '# Scale from the residuals, floored so a flat meter cannot divide by zero.',
        'residual = (out["_value"] - out["_expected"]).abs()',
        'mad = residual.groupby(out["device_code"], observed=True).median()',
        'out["_scale"] = (out["device_code"].map(mad) * MAD_TO_SIGMA).clip(lower=MIN_SCALE_KWH)',
    ]
}


# --------------------------------------------------------------- helpers ----

def font(run, size=12, bold=False, italic=False, name="Times New Roman", color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def para(doc_or_cell, text="", size=12, bold=False, italic=False, align=None,
         before=0, after=6, line=1.5, keep=False, first_line=None,
         left=None, hanging=None, name="Times New Roman", color=None):
    p = doc_or_cell.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line:
        pf.line_spacing = line
    pf.keep_with_next = keep
    if first_line is not None:
        pf.first_line_indent = Inches(first_line)
    if left is not None:
        pf.left_indent = Inches(left)
    if hanging is not None:
        pf.first_line_indent = Inches(-hanging)
    if align is not None:
        p.alignment = align
    if text:
        font(p.add_run(text), size=size, bold=bold, italic=italic,
             name=name, color=color)
    return p


def add_field(paragraph, code, size=9):
    run = paragraph.add_run()
    font(run, size=size)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), code)
    inner = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    inner.append(t)
    fld.append(inner)
    run._element.addnext(fld)


def page_numbers(section, fmt="decimal", start=1):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = OxmlElement("w:pgNumType")
        sectPr.append(pg)
    pg.set(qn("w:fmt"), fmt)
    pg.set(qn("w:start"), str(start))


def bottom_border(paragraph, size=6, color="808080"):
    ppr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    ppr.append(borders)


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_fill)
    tcpr.append(shd)


def cell_text(cell, text, bold=False, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.0
    font(p.add_run(text), size=size, bold=bold)


def make_table(doc, headers, rows, widths, size=10, header_size=10):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, head in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell_text(cell, head, bold=True, size=header_size)
        shade(cell, "E7EDE7")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value, size=size)
    fixed_layout(table)
    for i, width in enumerate(widths):
        table.columns[i].width = Inches(width)
    for row in table.rows:
        for i, width in enumerate(widths):
            row.cells[i].width = Inches(width)
    # repeat the header row when a table breaks across pages
    trpr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trpr.append(tblHeader)
    return table


def fixed_layout(table):
    tblpr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)


def set_cell_margins(table, top=40, bottom=40, left=90, right=90):
    tblpr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for tag, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{tag}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblpr.append(mar)


def picture(doc, path, width_in, marker):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    try:
        run.add_picture(str(path), width=Inches(width_in))
    except Exception:
        print('IMAGE FAILED:', path, Path(path).stat().st_size)
        raise
    return p


# ---------------------------------------------------------------- parsing ---

def load_content():
    text = "\n".join((HERE / name).read_text(encoding="utf-8") for name in CONTENT_FILES)
    blocks = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("@CHAPTER"):
            head, _, title = line.partition("|")
            blocks.append(("chapter", head.replace("@CHAPTER", "").strip(), title.strip()))
        elif line.startswith("@"):
            head, _, title = line.partition("|")
            blocks.append(("heading-major", head.replace("@", "").strip(), title.strip()))
        elif line.startswith("##"):
            body = line.lstrip("#").strip()
            if body.startswith("["):
                blocks.append(("lit", body))
            elif re.match(r"^\d+\.\d+\.", body):
                blocks.append(("subsection", body))
            else:
                blocks.append(("section", body))
        elif line.startswith("p: "):
            blocks.append(("para", line[3:].strip()))
        elif line.startswith("n: "):
            blocks.append(("num", line[3:].strip()))
        elif line.startswith("- "):
            blocks.append(("bullet", line[2:].strip()))
        elif line.startswith("[") and line.endswith("]"):
            head, *rest = line[1:-1].split("|")
            kind, _, key = head.partition(":")
            blocks.append((kind.lower(), key.strip(), *[part.strip() for part in rest]))
        else:
            blocks.append(("para", line.strip()))
    return blocks


# ----------------------------------------------------------------- build ----

def prescan(blocks):
    figures, tables, toc = [], [], []
    for block in blocks:
        kind = block[0]
        if kind == "chapter":
            toc.append((0, f"CHAPTER {block[1]}  {block[2]}", f"chap:{block[1]}"))
        elif kind == "heading-major":
            toc.append((0, block[1], f"major:{block[1]}"))
        elif kind == "section":
            toc.append((1, block[1], f"sec:{block[1]}"))
        elif kind in ("fig", "shot"):
            figures.append((block[2], block[3], f"fig:{block[2]}"))
        elif kind == "table":
            tables.append((block[2], block[3], f"tab:{block[2]}"))
    return figures, tables, toc


def build(page_map=None, path=OUT):
    blocks = load_content()
    figures, tables, toc = prescan(blocks)
    doc = Document()
    doc.core_properties.title = TITLE.title()
    doc.core_properties.author = ", ".join(name for name, _ in STUDENTS)
    doc.core_properties.subject = "B.E. project report, VTU, 2026-2027"
    doc.core_properties.comments = SHORT_TITLE

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.space_after = Pt(6)

    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(27.5)
    section.right_margin = Mm(22.5)
    section.top_margin = Mm(25)
    section.bottom_margin = Mm(16)
    section.header_distance = Mm(12)
    section.footer_distance = Mm(8)
    section.different_first_page_header_footer = True
    page_numbers(section, "lowerRoman", 1)

    foot = section.footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(foot, "PAGE")
    for paragraph in list(section.first_page_footer.paragraphs):
        for child in list(paragraph._p):
            if child.tag != qn("w:pPr"):
                paragraph._p.remove(child)

    page = lambda key: (page_map or {}).get(key, "\u2013")

    # ---------------------------------------------------------- title page --
    para(doc, "VISVESVARAYA TECHNOLOGICAL UNIVERSITY", 16, True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.0)
    para(doc, "BELAGAVI 590018, KARNATAKA", 12, False,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=18, line=1.0)
    para(doc, "A", 12, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, "PROJECT REPORT ON", 12, True, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=10, line=1.0)
    para(doc, "\u201cECOMIND AI: A TRACEABLE ENERGY ANALYTICS PLATFORM\u201d", 18, True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=6, line=1.05)
    para(doc, "for data quality, anomaly detection, forecasting and decision support",
         12, False, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=14, line=1.0)
    para(doc, "BACHELOR OF ENGINEERING", 13, True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.0)
    para(doc, "IN", 13, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.0)
    para(doc, "CSE (IoT & Cyber Security including Blockchain Technology)", 13, True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=14, line=1.0)
    para(doc, "Submitted by: -", 11.5, True, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=6, line=1.0)
    names = doc.add_table(rows=0, cols=2)
    names.alignment = WD_TABLE_ALIGNMENT.CENTER
    for name, usn in STUDENTS:
        cells = names.add_row().cells
        cell_text(cells[0], name, bold=True, size=11.5)
        cell_text(cells[1], usn, size=11.5, align=WD_ALIGN_PARAGRAPH.RIGHT)
    for row in names.rows:
        row.cells[0].width = Inches(3.1)
        row.cells[1].width = Inches(1.3)
    para(doc, "", 8, after=6, line=1.0)
    para(doc, "UNDER THE GUIDANCE OF", 11.5, True,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.0)
    para(doc, GUIDE, 11.5, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, "Assistant Professor", 11.5, False,
         align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, DEPT_LINE, 11.5, False, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=16, line=1.0)
    para(doc, COLLEGE, 12, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, COLLEGE_SUB, 10.5, False, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=0, line=1.0)
    para(doc, ADDRESS, 11, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, YEAR, 11.5, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)

    # ---------------------------------------------------------- certificate --
    doc.add_page_break()
    para(doc, COLLEGE, 15, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, COLLEGE_SUB, 10.5, False, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, ADDRESS, 10.5, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8, line=1.0)
    for line in DEPT.split("\n"):
        para(doc, line, 11.5, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
    para(doc, "CERTIFICATE", 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
         before=18, after=14, line=1.0)
    names_inline = ", ".join(f"{n} ({u})" for n, u in STUDENTS)
    cert = (f"Certified that the project work entitled \u201c{SHORT_TITLE}\u201d was carried out by "
            f"{names_inline}, bonafide students of {COLLEGE.title()}, in partial fulfilment for the "
            f"award of the degree of Bachelor of Engineering in Computer Science and Engineering "
            f"(IoT and Cyber Security including Blockchain Technology) of the Visvesvaraya "
            f"Technological University, Belagavi, during the academic year {YEAR}. It is certified "
            f"that all corrections and suggestions indicated for the internal assessment have been "
            f"incorporated in the report deposited in the departmental library. The project report "
            f"has been approved as it satisfies the academic requirements in respect of project work "
            f"prescribed for the said degree.")
    para(doc, cert, 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=12)
    para(doc, "Signature of the examiners", 11, True, after=24, line=1.0)
    sig = doc.add_table(rows=2, cols=3)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    heads = [(GUIDE, "Signature of the Guide"), (HOD, "Signature of the HOD"),
             (PRINCIPAL, "Signature of the Principal")]
    for i, (name, role) in enumerate(heads):
        cell_text(sig.rows[0].cells[i], name, bold=True, size=11,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(sig.rows[1].cells[i], role, size=11,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
    for row in sig.rows:
        for c in row.cells:
            c.width = Inches(2.05)
    para(doc, "", 8, after=18, line=1.0)
    para(doc, "External Viva", 11, True, after=4, line=1.0)
    viva = doc.add_table(rows=2, cols=3)
    viva.style = "Table Grid"
    hdr = ["Sl. No.", "Name of the examiners", "Signature with date"]
    for i, h in enumerate(hdr):
        cell_text(viva.rows[0].cells[i], h, bold=True, size=10)
    cell_text(viva.rows[1].cells[0], "1", size=10)
    cell_text(viva.rows[1].cells[1], "", size=10)
    cell_text(viva.rows[1].cells[2], "", size=10)
    for row in viva.rows:
        row.cells[0].width = Inches(0.8)
        row.cells[1].width = Inches(3.0)
        row.cells[2].width = Inches(2.4)

    # ------------------------------------------------------- acknowledgement --
    doc.add_page_break()
    para(doc, "ACKNOWLEDGEMENT", 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=14, line=1.0)
    ack = [
        ("With great pride, we convey our gratitude and appreciation to our alma mater, "
         f"{COLLEGE.title()}, for giving us the platform and the freedom needed to complete this project."),
        (f"We express our sincere thanks to {PRINCIPAL}, Principal of {COLLEGE.title()}, for providing "
         "the infrastructure and the encouragement that made this work possible."),
        (f"We express our whole-hearted gratitude to {HOD}, Head of the Department of CSE "
         "(IoT & Cyber Security including Blockchain Technology), for the guidance, the reviews and the "
         "constant support extended throughout the project."),
        (f"It is our pleasure to thank our guide, {GUIDE}, Department of CSE (IoT & Cyber Security "
         f"including Blockchain Technology), and the project coordinator, {COORDINATOR}, whose comments "
         "on the design, the measurements and the writing improved this report at every stage."),
        ("We also thank the teaching and non-teaching staff of the department for their help during the "
         "review presentations, and our classmates and families for their patience during the long runs "
         "and the longer debug sessions."),
        "Above all, we thank each other for the disagreements that made the design better.",
    ]
    for text in ack:
        para(doc, text, 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=8)
    para(doc, "", 8, after=12, line=1.0)
    for name, _ in STUDENTS:
        para(doc, name, 12, True, align=WD_ALIGN_PARAGRAPH.RIGHT, after=0, line=1.0)

    # ---------------------------------------------------------- declaration --
    doc.add_page_break()
    para(doc, "DECLARATION", 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
         after=14, line=1.0)
    para(doc, (f"We declare that this project report titled \u201c{SHORT_TITLE}\u201d, submitted in "
               "partial fulfilment of the degree of Bachelor of Engineering in CSE (IoT & Cyber Security "
               "including Blockchain Technology), is a record of original work carried out by us under "
               f"the supervision of {GUIDE}, Department of CSE (IoT & Cyber Security including Blockchain "
               "Technology), and has not formed the basis for the award of any other degree in this or "
               "any other institution or university. In keeping with the ethical practice of reporting "
               "scientific information, due acknowledgements have been made wherever the findings of "
               "others have been cited."),
         12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=16)
    para(doc, "Place: Bengaluru", 12, after=0, line=1.0)
    para(doc, "Date:", 12, after=18, line=1.0)
    decl = doc.add_table(rows=1, cols=3)
    decl.style = "Table Grid"
    for i, head in enumerate(["Sl. No.", "Name of the student", "USN"]):
        cell_text(decl.rows[0].cells[i], head, bold=True, size=10.5)
    for i, (name, usn) in enumerate(STUDENTS, start=1):
        cells = decl.add_row().cells
        cell_text(cells[0], str(i), size=10.5)
        cell_text(cells[1], name, size=10.5)
        cell_text(cells[2], usn, size=10.5)
    for row in decl.rows:
        row.cells[0].width = Inches(0.7)
        row.cells[1].width = Inches(3.3)
        row.cells[2].width = Inches(2.0)

    # ------------------------------------------------------------- abstract --
    doc.add_page_break()
    para(doc, "ABSTRACT", 16, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=14, line=1.0)
    abstract = [
        ("Hourly electricity data is now common in buildings and campuses, but it is rarely ready for a "
         "decision. Readings repeat or go missing, a spike may be a fault or a metering error, and a chart "
         "of consumption does not say what the expected value was, what the excess cost, or who should act. "
         "EcoMind AI is a self-hosted platform that turns a CSV or XLSX export of hourly meter readings into "
         "a connected and auditable set of results."),
        ("The platform runs ten stages. Six preparation stages import the export, assign a role to every "
         "column with visible evidence, score data quality across five dimensions, build a leakage-free "
         "modelling matrix, and race six regression models on one chronological split. Four decision stages "
         "score readings against a robust per-meter hour-of-week baseline, merge consecutive flags into "
         "anomaly episodes with reason codes, forecast demand for four horizons with an uncertainty band, "
         "price energy and carbon with one shared tariff model, and produce ranked maintenance actions with "
         "payback and confidence. Every stage stores a versioned snapshot, so each figure on a screen can be "
         "traced to the rows, baseline and settings behind it."),
        ("On a public export of 236,757 hourly rows from nine whole-building meters, the quality score is "
         "99.8 and the detector reports 5,541 episodes (2.35% of scanned readings) representing 15.15 GWh of "
         "excess energy, Rs. 2.82 million and 7,577 t of carbon dioxide; the action stage converts them into "
         "34 recommendations worth 3.95 GWh and Rs. 790,782. The selected linear model reaches a coefficient "
         "of determination of 0.0779 and a backtest mean absolute percentage error of 49.23%, both reported "
         "as measured. The full run completes in about 220 seconds and the backend suite passes 247 tests."),
        ("The contribution is not a new algorithm but the workflow and the audit trail around it: quality "
         "checking, explanation, economics and action joined in one system that reports what it measured, "
         "including a weak forecast. The limits are stated as well, chiefly the absence of labelled fault "
         "data, which prevents precision and recall from being computed."),
    ]
    for text in abstract:
        para(doc, text, 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=8)
    p = para(doc, "", 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=6)
    font(p.add_run("Keywords: "), size=12, bold=True)
    font(p.add_run("energy analytics, data quality, anomaly detection, episode merging, "
                   "forecasting, traceability, decision support, carbon accounting."), size=12)

    # ------------------------------------------------------ lists & contents --
    def index_table(heading, first_head, rows, indent_levels=False,
                    widths=(1.0, 4.45, 0.75)):
        doc.add_page_break()
        para(doc, heading, 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
             after=12, line=1.0)
        table = doc.add_table(rows=1, cols=3)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        for i, head in enumerate([first_head, "Title", "Page No."]):
            cell = table.rows[0].cells[i]
            cell_text(cell, head, bold=True, size=10.5)
            shade(cell, "E7EDE7")
        for number, title, key in rows:
            cells = table.add_row().cells
            cell_text(cells[0], number, size=10.5)
            cells[1].text = ""
            p = cells[1].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            if indent_levels and number == "":
                p.paragraph_format.left_indent = Inches(0.18)
            font(p.add_run(title), size=10.5, bold=(indent_levels and number != ""))
            cell_text(cells[2], str(page(key)), size=10.5,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
        fixed_layout(table)
        for i, width in enumerate(widths):
            table.columns[i].width = Inches(width)
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
        set_cell_margins(table)

    index_table("LIST OF FIGURES", "Figure No.", figures)
    index_table("LIST OF TABLES", "Table No.", tables)

    contents_rows = []
    for level, title, key in toc:
        if level == 0:
            number, _, name = title.partition("  ")
            contents_rows.append((number, name, key))
        else:
            number, _, name = title.partition(" ")
            contents_rows.append(("", title, key))
    index_table("CONTENTS", "Chapter", contents_rows, indent_levels=True,
                widths=(1.3, 4.15, 0.75))

    # body
    numbered = 0
    current_chapter = None
    want_break = False
    body_started = False

    for block in blocks:
        kind = block[0]
        if kind == "chapter":
            num, title = block[1], block[2]
            start_new_page = body_started
            if not body_started:
                # close the front matter and start the arabic section
                new_section = doc.add_section(WD_SECTION.NEW_PAGE)
                new_section.page_width = Mm(210)
                new_section.page_height = Mm(297)
                new_section.left_margin = Mm(27.5)
                new_section.right_margin = Mm(22.5)
                new_section.top_margin = Mm(25)
                new_section.bottom_margin = Mm(16)
                new_section.header_distance = Mm(12)
                new_section.footer_distance = Mm(8)
                new_section.different_first_page_header_footer = False
                page_numbers(new_section, "decimal", 1)
                new_section.header.is_linked_to_previous = False
                new_section.footer.is_linked_to_previous = False
                head = new_section.header.paragraphs[0]
                head.alignment = WD_ALIGN_PARAGRAPH.CENTER
                head.paragraph_format.space_after = Pt(0)
                head.paragraph_format.line_spacing = 1.0
                font(head.add_run(SHORT_TITLE), 8.5, bold=True)
                sub = new_section.header.add_paragraph()
                sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
                sub.paragraph_format.space_after = Pt(2)
                sub.paragraph_format.line_spacing = 1.0
                font(sub.add_run(f"{DEPT_LINE}   |   {YEAR}"), 8)
                bottom_border(sub)
                foot = new_section.footer.paragraphs[0]
                foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
                font(foot.add_run("Page "), 9)
                add_field(foot, "PAGE")
                # section 1 keeps an empty header; it must not inherit this one
                first_header = doc.sections[0].header
                first_header.is_linked_to_previous = False
                for paragraph in list(first_header.paragraphs):
                    for run in list(paragraph.runs):
                        run._element.getparent().remove(run._element)
                body_started = True
            head_p = para(doc, f"CHAPTER {num}", 16, True,
                          align=WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.0,
                          keep=True)
            if start_new_page:
                head_p.paragraph_format.page_break_before = True
            para(doc, title, 16, True, align=WD_ALIGN_PARAGRAPH.CENTER, after=16, line=1.0)
            current_chapter = num
            numbered = 0
        elif kind == "heading-major":
            label, title = block[1], block[2]
            head_p = para(doc, label, 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
                          after=4, line=1.0, keep=True)
            head_p.paragraph_format.page_break_before = True
            if title:
                para(doc, title, 16, True, align=WD_ALIGN_PARAGRAPH.CENTER,
                     after=16, line=1.0)
            if label == "BIBLIOGRAPHY":
                for i, entry in enumerate(BIBLIOGRAPHY, start=1):
                    bp = doc.add_paragraph()
                    bf = bp.paragraph_format
                    bf.left_indent = Inches(0.45)
                    bf.first_line_indent = Inches(-0.45)
                    bf.space_after = Pt(4)
                    bf.line_spacing = 1.15
                    bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    font(bp.add_run(f"[{i}]	"), 11.5)
                    font(bp.add_run(entry), 11.5)
            current_chapter = None
            numbered = 0
        elif kind == "section":
            para(doc, block[1], 13, True, before=14, after=6, keep=True, line=1.15)
            numbered = 0
        elif kind == "lit":
            para(doc, block[1], 12, True, before=9, after=2, keep=True, line=1.15)
        elif kind == "subsection":
            para(doc, block[1], 12, True, before=10, after=4, keep=True, line=1.15)
            numbered = 0
        elif kind == "para":
            text = block[1]
            lead = "Relevance to the proposed system:"
            if text.startswith(lead):
                p = para(doc, "", 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6)
                font(p.add_run(lead), 12, bold=True)
                font(p.add_run(text[len(lead):]), 12)
            else:
                para(doc, text, 12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6)
        elif kind in ("num", "bullet"):
            numbered += 1
            prefix = f"{numbered}. " if kind == "num" else "\u2022  "
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.45)
            pf.first_line_indent = Inches(-0.25)
            pf.space_before = Pt(0)
            pf.space_after = Pt(6)
            pf.line_spacing = 1.5
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            font(p.add_run(prefix + block[1]), 12)
        elif kind == "fig":
            key, label, caption = block[1], block[2], block[3]
            img_path = FIG / f"fig_{key}.png"
            picture(doc, img_path, 6.1, label)
            para(doc, f"{label}  {caption}", 10, align=WD_ALIGN_PARAGRAPH.CENTER,
                 after=12, line=1.0)
        elif kind == "shot":
            name, label, caption = block[1], block[2], block[3]
            img_path = shot_path(name)
            picture(doc, img_path, 6.1, label)
            para(doc, f"{label}  {caption}", 10, align=WD_ALIGN_PARAGRAPH.CENTER,
                 after=12, line=1.0)
        elif kind == "table":
            key, label, caption = block[1], block[2], block[3]
            headers, rows, widths = TABLES[key]
            para(doc, f"{label}  {caption}", 10, True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 before=8, after=4, line=1.0, keep=True)
            table = make_table(doc, headers, rows, widths)
            set_cell_margins(table)
            para(doc, "", 6, after=8, line=1.0)
        elif kind == "eq":
            key, label = block[1], block[2]
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.space_before = Pt(6)
            pf.space_after = Pt(8)
            pf.line_spacing = 1.0
            font(p.add_run(EQUATIONS[key]), 12, italic=False)
            font(p.add_run(f"        {label}"), 11)
        elif kind == "code":
            key, label, caption = block[1], block[2], block[3]
            para(doc, f"{label}  {caption}", 10, True, align=WD_ALIGN_PARAGRAPH.CENTER,
                 before=8, after=4, line=1.0, keep=True)
            table = doc.add_table(rows=1, cols=1)
            table.style = "Table Grid"
            cell = table.rows[0].cells[0]
            cell.text = ""
            shade(cell, "F4F6F2")
            first = True
            for line in CODE[key]:
                p = cell.paragraphs[0] if first else cell.add_paragraph()
                first = False
                pf = p.paragraph_format
                pf.space_before = Pt(0)
                pf.space_after = Pt(0)
                pf.line_spacing = 1.0
                font(p.add_run(line if line else " "), 8.5, name="Consolas")
            para(doc, "", 6, after=8, line=1.0)

    doc.save(path)
    return figures, tables, toc


def convert_pdf(docx_path):
    out_dir = docx_path.parent
    candidates = [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ]
    soffice = next((c for c in candidates if Path(c).exists()), None)
    if not soffice:
        soffice = "soffice"
    subprocess.run([soffice, "--headless", "--convert-to", "pdf",
                    "--outdir", str(out_dir), str(docx_path)],
                   check=True, capture_output=True, timeout=600)
    return out_dir / (docx_path.stem + ".pdf")


def measure(pdf_path, keys):
    import pymupdf

    doc = pymupdf.open(pdf_path)
    lines_by_page = []
    for page in doc:
        lines_by_page.append([line.strip() for line in page.get_text().splitlines()
                              if line.strip()])

    body_start = None
    for index, lines in enumerate(lines_by_page):
        if any(re.fullmatch(r"Page \d+", line) for line in lines):
            body_start = index
            break
    if body_start is None:
        raise RuntimeError("could not locate the first body page")

    locations = {}
    for key, kind, target in keys:
        for index in range(body_start, len(lines_by_page)):
            lines = lines_by_page[index]
            joined = " ".join(lines)
            if kind in ("fig", "tab"):
                hit = any(line.startswith(target + " ") for line in lines)
            else:
                hit = re.sub(r"\s+", " ", target) in joined
            if hit:
                locations[key] = index - body_start + 1
                break
    return locations, body_start, len(doc)


def keys_for(figures, tables, toc):
    keys = []
    for _, _, key in toc:
        if key.startswith("chap:"):
            keys.append((key, "chapter", f"CHAPTER {key.split(':')[1]}"))
        elif key.startswith("major:"):
            keys.append((key, "major", key.split(":", 1)[1]))
        else:
            keys.append((key, "sec", key.split(":", 1)[1]))
    for _, _, key in figures:
        keys.append((key, "fig", key.split(":", 1)[1]))
    for _, _, key in tables:
        keys.append((key, "tab", key.split(":", 1)[1]))
    return keys


def main():
    figures, tables, toc = build(None)
    pdf = convert_pdf(OUT)
    try:
        pages, front, total = measure(pdf, keys_for(figures, tables, toc))
    except Exception as exc:  # keep the first pass usable for debugging
        print("measurement failed:", exc)
        print("front/build written to", OUT, pdf)
        return
    print(f"pass 1: {total} pages, {front} front-matter pages, {len(pages)} located items")
    missing = [k for _, _, k in toc if k not in pages]
    if missing:
        print("unlocated:", missing[:10])
    build(pages)
    pdf = convert_pdf(OUT)
    print("wrote", OUT, "and", pdf)


if __name__ == "__main__":
    main()
