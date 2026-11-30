"""Draw the project report's diagrams.

One visual language for the whole document: light mint fills, dark ink text,
thin rules, orthogonal arrows. Figures are 6.1 in wide at 600 dpi so they sit
inside the A4 text column without rescaling in Word. All coordinates live on a
100 x 100 grid; the canvas height controls the printed aspect ratio.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from pathlib import Path

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)

INK = "#16241c"
GREY = "#5b6b60"
LINE = "#8aa094"
MINT = "#e8f4e6"
MINT_2 = "#d6ebd2"
MINT_3 = "#f5faf4"
TEAL = "#e0f0ee"
WARN = "#f7eee3"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": INK})

W = 6.1


def canvas(height_in: float):
    f = plt.figure(figsize=(W, height_in), dpi=600)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return f, ax


def box(ax, x, y, w, h, title, sub=None, subs=None, fill=MINT, edge=LINE,
        fs=7.2, subfs=6.0, bold=True, radius=0.8, lw=0.8, color=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle=f"round,pad=0,rounding_size={radius}",
                                facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2))
    if subs:
        ax.text(x + w / 2, y + h - 2.4, title, ha="center", va="top", fontsize=fs,
                fontweight="bold" if bold else "normal", color=color, zorder=3)
        for i, line in enumerate(subs):
            ax.text(x + w / 2, y + h - 7.0 - i * 3.2, line, ha="center", va="top",
                    fontsize=subfs, color=GREY, zorder=3)
    elif sub:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=color, zorder=3)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=subfs,
                color=GREY, zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=color, zorder=3)


def arrow(ax, x1, y1, x2, y2, color=INK, lw=0.85, style="-|>", ls="-", shrink=1.2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=7,
                                 linewidth=lw, color=color, linestyle=ls,
                                 shrinkA=shrink, shrinkB=shrink, zorder=1))


def elbow(ax, pts, color=INK, lw=0.9):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, zorder=1, solid_capstyle="butt")
    arrow(ax, xs[-2], ys[-2], xs[-1], ys[-1], color=color, lw=lw)


def label(ax, x, y, text, fs=5.8, color=GREY, ha="center", va="center",
          style="normal", weight="normal", family="DejaVu Sans"):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, style=style,
            fontweight=weight, zorder=4, family=family)


# ── Figure 6.1: ten-stage workflow ────────────────────────────────────
def workflow():
    f, ax = canvas(3.5)
    ax.add_patch(Rectangle((0.8, 56), 98.4, 40, facecolor=MINT_3, edgecolor="#cfdfd2", lw=0.6, zorder=0))
    ax.add_patch(Rectangle((0.8, 4), 98.4, 40, facecolor="#f8f9f8", edgecolor="#dde2de", lw=0.6, zorder=0))
    label(ax, 2.6, 91, "PREPARATION", fs=5.8, ha="left", weight="bold", color="#3f6b4a")
    label(ax, 2.6, 86.4, "six recorded stages", fs=5.4, ha="left")
    label(ax, 2.6, 39, "DECISION", fs=5.8, ha="left", weight="bold", color="#33635e")
    label(ax, 2.6, 34.4, "four recorded stages", fs=5.4, ha="left")

    prep = [("01", "Library"), ("02", "Import"), ("03", "Schema"),
            ("04", "Quality"), ("05", "Transform"), ("06", "Models")]
    dec = [("07", "Anomaly"), ("08", "Forecast"), ("09", "Actions"), ("10", "Report")]

    x0, gap, bw, bh = 18.0, 1.5, 11.9, 22.0
    for i, (no, name) in enumerate(prep):
        x = x0 + i * (bw + gap)
        box(ax, x, 62, bw, bh, name, fill=MINT)
        label(ax, x + bw / 2, 79.5, no, fs=5.6, color="#4f7f5a")
        if i:
            arrow(ax, x - gap + 0.2, 73, x - 0.3, 73, color="#5f7f68", lw=0.75)

    last_x = x0 + 5 * (bw + gap) + bw / 2
    elbow(ax, [(last_x, 61.4), (last_x, 52), (x0 + bw / 2, 52), (x0 + bw / 2, 46.6)],
          color="#4f7f5a", lw=0.85)
    label(ax, last_x - 0.8, 49.4, "all six complete", fs=5.3, ha="right", color="#4f7f5a")

    for i, (no, name) in enumerate(dec):
        x = x0 + i * (bw + gap)
        box(ax, x, 12, bw, bh, name, fill=TEAL)
        label(ax, x + bw / 2, 29.5, no, fs=5.6, color="#3f6f6a")
        if i:
            arrow(ax, x - gap + 0.2, 23, x - 0.3, 23, color="#3f6f6a", lw=0.75)

    label(ax, 66, 92.4, "each stage writes a versioned snapshot", fs=5.3, ha="left", color="#5f7f68")
    f.savefig(OUT / "fig_workflow.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 6.2: runtime architecture ─────────────────────────────────
def architecture():
    f, ax = canvas(4.15)
    layers = [
        (80, 14, "Browser", "React 19 + TypeScript SPA · TanStack Query · Recharts", MINT_3),
        (58, 14, "API", "FastAPI · JWT (HS256) · upload limits · stage order · SSE stream", MINT),
        (34, 16, "Analytics services",
         "import · schema · quality · transform · model race · anomalies · forecast · actions · report", MINT_2),
        (14, 12, "Storage", "SQLite (WAL), 23 tables · uploaded files · processed copies · stage snapshots", TEAL),
    ]
    for y, h, title, sub, fill in layers:
        box(ax, 2, y, 96, h, title, sub, fill=fill, fs=7.8, subfs=6.1, radius=1.0)

    arrow(ax, 34, 79.4, 34, 72.8)
    arrow(ax, 60, 72.8, 60, 79.4, color="#5f7f68", ls=(0, (2.2, 1.8)))
    label(ax, 32.6, 76.2, "HTTPS / JSON", fs=5.3, ha="right")
    label(ax, 61.6, 76.2, "SSE progress", fs=5.3, ha="left", color="#4f7f5a")

    arrow(ax, 34, 57.4, 34, 50.8)
    arrow(ax, 60, 50.8, 60, 57.4, color="#5f7f68", ls=(0, (2.2, 1.8)))
    label(ax, 32.6, 54.2, "stage calls", fs=5.3, ha="right")
    label(ax, 61.6, 54.2, "snapshots", fs=5.3, ha="left", color="#4f7f5a")

    arrow(ax, 34, 33.4, 34, 26.8)
    arrow(ax, 60, 26.8, 60, 33.4, color="#5f7f68", ls=(0, (2.2, 1.8)))
    label(ax, 32.6, 30.2, "read / write", fs=5.3, ha="right")

    box(ax, 2, 1.2, 96, 9.4, "Shared contracts",
        "column roles · tariff bands · carbon factor · baseline version · model feature list",
        fill=WARN, fs=6.8, subfs=5.8, radius=0.9)
    f.savefig(OUT / "fig_architecture.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 6.3: data flow and snapshots ──────────────────────────────
def dataflow():
    f, ax = canvas(2.8)
    prep = [
        ("CSV / XLSX", ["raw export", "unmodified"]),
        ("dataset v1", ["source rows", "preserved"]),
        ("processed", ["typed copy", "roles assigned"]),
        ("matrix", ["8 features", "chronological"]),
        ("model", ["winner and", "feature list"]),
    ]
    dec = [
        ("baseline", ["per meter", "hour-of-week"]),
        ("episodes", ["scored with", "reason codes"]),
        ("forecast", ["bounded", "horizons"]),
        ("actions", ["savings and", "payback"]),
        ("report", ["12 sections", "6 exports"]),
    ]
    bw, gap, x0 = 17.0, 1.9, 2.0
    for row, (items, y, fill) in enumerate(((prep, 56, MINT), (dec, 12, TEAL))):
        for i, (title, subs) in enumerate(items):
            x = x0 + i * (bw + gap)
            box(ax, x, y, bw, 21, title, subs=subs, fill=fill, fs=6.8, subfs=5.4, radius=0.8)
            if i:
                arrow(ax, x - gap + 0.25, y + 10.5, x - 0.25, y + 10.5, color="#5f7f68", lw=0.75)
    last_x = x0 + 4 * (bw + gap) + bw / 2
    elbow(ax, [(last_x, 55.4), (last_x, 46), (x0 + bw / 2, 46), (x0 + bw / 2, 36.6)],
          color="#4f7f5a", lw=0.85)
    label(ax, 55, 49.4, "all six preparation stages complete", fs=5.3, color="#4f7f5a")
    label(ax, 50, 2.8,
          "every artefact is a stored snapshot, and every arrow reads the previous snapshot",
          fs=5.3, color="#5f7f68")
    f.savefig(OUT / "fig_dataflow.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 6.4: core data model ──────────────────────────────────────
def datamodel():
    f, ax = canvas(3.2)
    ents = [
        (2, 74, "Dataset", ["id · name · rows", "domain · created"], MINT),
        (25.5, 74, "SchemaColumn", ["role · confidence", "evidence"], MINT),
        (49, 74, "QualityResult", ["dimension · score", "rule · passed"], MINT),
        (72.5, 74, "Model", ["algo · R2 · RMSE", "feature list"], MINT),
        (2, 40, "Baseline", ["meter · version", "how / hod medians"], TEAL),
        (25.5, 40, "Anomaly", ["episode · excess", "severity · reason"], TEAL),
        (49, 40, "Forecast", ["horizon · energy", "band · model id"], TEAL),
        (72.5, 40, "Recommendation", ["saving · payback", "priority · confidence"], TEAL),
        (72.5, 6, "Report", ["12 sections", "export format"], WARN),
    ]
    for x, y, name, lines, fill in ents:
        box(ax, x, y, 21, 18, name, subs=lines, fill=fill, fs=6.6, subfs=5.2, radius=0.7)

    for (x1, x2) in ((23, 25.5), (46.5, 49), (70, 72.5)):
        arrow(ax, x1, 83, x2, 83, lw=0.7, color="#5f7f68")
        arrow(ax, x1, 49, x2, 49, lw=0.7, color="#5f7f68")
    # Dataset owns one artefact per stage
    elbow(ax, [(12.5, 73.6), (12.5, 58.6)], lw=0.7, color="#5f7f68")
    arrow(ax, 83, 39.6, 83, 24.4, lw=0.7, color="#5f7f68")
    label(ax, 11.4, 67, "one dataset owns\none artefact per stage", fs=5.0, ha="right", color=GREY)
    label(ax, 50, 95, "stage artefacts written per run", fs=5.4, color=GREY)
    f.savefig(OUT / "fig_datamodel.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 7.1: anomaly pipeline ─────────────────────────────────────
def anomaly():
    f, ax = canvas(3.95)
    steps = [
        ("Reading", "meter m at hour t", MINT),
        ("Baseline", "hour-of-week and hour-of-day medians", MINT),
        ("Residual", "actual − expected", MINT),
        ("Robust scale", "0.6745 × MAD, floor 0.05", MINT),
        ("Flag", "robust z above 6, positive only", MINT_2),
        ("Merge", "consecutive flags become one episode", TEAL),
        ("Reason code", "ordered rules, one per episode", TEAL),
        ("Severity and cost", "score → band → shared tariff", TEAL),
    ]
    y = 90.5
    for i, (title, sub, fill) in enumerate(steps):
        box(ax, 6, y, 88, 9.4, title, sub, fill=fill, fs=7.4, subfs=5.8, radius=0.8)
        if i:
            arrow(ax, 50, y + 11.4, 50, y + 9.8, lw=0.8)
        y -= 11.4
    label(ax, 50, 4.2, "the same pass runs for every meter, so a site-wide baseline cannot hide an abnormal meter",
          fs=5.3, color="#5f7f68")
    f.savefig(OUT / "fig_anomaly.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 7.2: model race ───────────────────────────────────────────
def modelrace():
    f, ax = canvas(3.1)
    names = ["Linear", "Ridge", "Gradient\nboosting", "Extra\ntrees", "XGBoost", "Random\nforest"]
    bw, gap, x0 = 12.4, 3.0, 3.0
    for i, name in enumerate(names):
        x = x0 + i * (bw + gap)
        box(ax, x, 78, bw, 14, name, fill=MINT_3, fs=5.9, radius=0.7)
        ax.plot([x + bw / 2, x + bw / 2], [77.6, 73.0], color="#9aada2", lw=0.55, zorder=1)
    ax.plot([x0 + bw / 2, x0 + 5 * (bw + gap) + bw / 2], [73.0, 73.0], color="#9aada2", lw=0.55, zorder=1)
    arrow(ax, 50, 73.0, 50, 68.4, color="#9aada2", lw=0.55)
    box(ax, 12, 48, 76, 18, "One chronological split · last 30% held out",
        "R² · RMSE · MAE · training time · feature contributions",
        fill=MINT, fs=6.8, subfs=5.8, radius=0.8)
    arrow(ax, 50, 47.4, 50, 40.4, lw=0.8)
    box(ax, 12, 20, 76, 18, "Composite score",
        "S = 0.50 R²ₙ + 0.35 RMSEₙ + 0.15 Speedₙ", fill=MINT_2, fs=6.8, subfs=5.8, radius=0.8)
    arrow(ax, 50, 19.4, 50, 12.4, lw=0.8)
    box(ax, 12, 2, 76, 9, "Winner recorded with the criterion it won on",
        fill=WARN, fs=6.2, radius=0.8)
    label(ax, 90.5, 60, "margin ≤ 0.02\nrecorded as a near-tie", fs=5.2, ha="center", color="#8a6a45")
    f.savefig(OUT / "fig_modelrace.png", dpi=600, facecolor="white")
    plt.close(f)


# ── Figure 9.4: traceability chain ───────────────────────────────────
def traceability():
    f, ax = canvas(1.45)
    rows = [
        ("Baseline", "2,493 kWh", MINT),
        ("Observation", "33,525 kWh", MINT),
        ("Anomaly", "31,031 kWh", MINT_2),
        ("Economics", "Rs. 6,057", TEAL),
        ("Action", "Rs. 193,783", TEAL),
        ("Report", "unchanged", WARN),
    ]
    bw, gap, x0 = 15.2, 1.2, 1.2
    for i, (title, value, fill) in enumerate(rows):
        x = x0 + i * (bw + gap)
        box(ax, x, 30, bw, 44, title, sub=value, fill=fill, fs=7.4, subfs=6.2, radius=0.7)
        if i:
            arrow(ax, x - gap + 0.2, 52, x - 0.2, 52, color="#5f7f68", lw=0.7)
    f.savefig(OUT / "fig_traceability.png", dpi=600, facecolor="white")
    plt.close(f)


if __name__ == "__main__":
    workflow()
    architecture()
    dataflow()
    datamodel()
    anomaly()
    modelrace()
    traceability()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
