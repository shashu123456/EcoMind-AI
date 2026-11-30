#!/usr/bin/env python3
"""Redraw all six manuscript figures in a single, print-quality academic style.

Every plotted value is identical to the figures supplied with the draft; only the
rendering is new (Times New Roman, 600 dpi, restrained greys, thin rules).
"""
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Polygon

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "paper_build" / "figures_new"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1a1a1a"
GREY = "#6e6e6e"
LIGHT = "#d9d9d9"
BAND = "#f4f4f4"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.linewidth": 0.7,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "savefig.dpi": 600,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
    "pdf.fonttype": 42,
})


def save(fig, name):
    path = OUT / name
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    print("wrote", path)


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return fig, ax


def box(ax, cx, cy, w, h, text, fs=7.0, face="white", weight="normal", lw=0.7):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor=face,
                           edgecolor=INK, linewidth=lw, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
            zorder=3, weight=weight, linespacing=1.25, color=INK)


def diamond(ax, cx, cy, w, h, text, fs=6.6):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=INK,
                         linewidth=0.7, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=3,
            linespacing=1.2, color=INK)


def arrow(ax, points, label=None, fs=6.5, lab_xy=None, lab_ha="center",
          lab_va="center", style="-|>", lw=0.7, ls="-"):
    last = len(points) - 2
    for i, (a, b) in enumerate(zip(points[:-1], points[1:])):
        head = style if i == last else "-"
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle=head, mutation_scale=7,
                                     linewidth=lw, color=INK, shrinkA=0,
                                     shrinkB=0, zorder=1, linestyle=ls,
                                     joinstyle="miter", capstyle="butt"))
    if label and lab_xy:
        ax.text(lab_xy[0], lab_xy[1], label, fontsize=fs, ha=lab_ha,
                va=lab_va, color=INK, style="italic", zorder=4,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.8))


# --------------------------------------------------------------------------- #
# Fig. 1  ten-stage workflow
# --------------------------------------------------------------------------- #
def fig1():
    fig, ax = canvas(6.9, 2.95)

    prep = ["1. Dataset Library", "2. Import Dataset", "3. Schema Discovery",
            "4. Data Quality", "5. Transformation", "6. Model Selection"]
    dec = ["7. Anomaly Detection", "8. Energy Forecasting", "9. Action Plan",
           "10. Report"]

    bw, bh = 0.285, 0.105
    lx, rx = 0.175, 0.735

    ax.add_patch(Rectangle((0.012, 0.125), 0.325, 0.83, facecolor=BAND,
                           edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((0.578, 0.155), 0.315, 0.80, facecolor=BAND,
                           edgecolor="none", zorder=0))
    ax.text(0.175, 0.975, "PREPARATION", ha="center", va="center", fontsize=7.2,
            weight="bold", color=INK, zorder=3)
    ax.text(0.735, 0.975, "DECISION", ha="center", va="center", fontsize=7.2,
            weight="bold", color=INK, zorder=3)

    ys = [0.895 - i * 0.137 for i in range(6)]
    dy = [0.885 - i * 0.213 for i in range(4)]
    for label, cy in zip(prep, ys):
        box(ax, lx, cy, bw, bh, label)
    for label, cy in zip(dec, dy):
        box(ax, rx, cy, bw, bh, label)

    for a, b in zip(ys[:-1], ys[1:]):
        arrow(ax, [(lx, a - bh / 2), (lx, b + bh / 2)])
    for a, b in zip(dy[:-1], dy[1:]):
        arrow(ax, [(rx, a - bh / 2), (rx, b + bh / 2)])

    gx, gy, gw, gh = 0.455, ys[-1], 0.165, 0.235
    diamond(ax, gx, gy, gw, gh, "all six\ncomplete?", fs=6.4)

    arrow(ax, [(lx + bw / 2, ys[-1]), (gx - gw / 2, gy)])
    arrow(ax, [(gx, gy + gh / 2), (gx, dy[0]), (rx - bw / 2, dy[0])],
          label="yes", lab_xy=(gx + 0.012, (gy + gh / 2 + dy[0]) / 2),
          lab_ha="left")
    arrow(ax, [(gx, gy - gh / 2), (gx, 0.048), (lx, 0.048),
               (lx, ys[-1] - bh / 2)], label="no",
          lab_xy=(0.30, 0.048), lab_va="bottom")

    save(fig, "fig1_workflow.png")


# --------------------------------------------------------------------------- #
# Fig. 2  runtime architecture
# --------------------------------------------------------------------------- #
def fig2():
    fig, ax = canvas(6.5, 2.9)

    rows = [
        (0.870, "Client: React 19 and TypeScript single-page application",
         "Vite build, TanStack Query for server state, Recharts for charts"),
        (0.665, "API: FastAPI on Python 3.11",
         "JWT authentication, upload limits, stage-order enforcement"),
        (0.460, "Analytics services",
         "schema · quality · transformation · model race · anomaly · forecast · actions · report"),
        (0.255, "Storage: SQLite in WAL mode",
         "23 tables, one versioned snapshot per stage"),
    ]
    for cy, title, sub in rows:
        ax.add_patch(Rectangle((0.05, cy - 0.065), 0.90, 0.13, facecolor="white",
                               edgecolor=INK, linewidth=0.7, zorder=2))
        ax.text(0.5, cy + 0.026, title, ha="center", va="center", fontsize=7.2,
                weight="bold", zorder=3, color=INK)
        ax.text(0.5, cy - 0.030, sub, ha="center", va="center", fontsize=6.6,
                zorder=3, color=INK)

    arrow(ax, [(0.30, 0.805), (0.30, 0.730)], style="<|-|>")
    ax.text(0.315, 0.7675, "HTTP/JSON requests", fontsize=6.3, ha="left",
            va="center", color=INK)
    arrow(ax, [(0.70, 0.730), (0.70, 0.805)], style="<|-|>")
    ax.text(0.685, 0.7675, "stage progress (SSE)", fontsize=6.3, ha="right",
            va="center", color=INK)

    arrow(ax, [(0.5, 0.600), (0.5, 0.525)], style="<|-|>")
    ax.text(0.515, 0.5625, "stage calls", fontsize=6.3, ha="left", va="center")

    arrow(ax, [(0.5, 0.395), (0.5, 0.320)], style="<|-|>")
    ax.text(0.515, 0.3575, "snapshot read and write", fontsize=6.3, ha="left",
            va="center")

    ax.add_patch(Rectangle((0.10, 0.030), 0.80, 0.080, facecolor=BAND,
                           edgecolor=GREY, linewidth=0.6, linestyle=(0, (3, 2)),
                           zorder=2))
    ax.text(0.5, 0.070, "shared contracts — schema definitions · tariff · "
                        "carbon factor · baseline version",
            ha="center", va="center", fontsize=6.6, color=INK, zorder=3)
    ax.add_patch(FancyArrowPatch((0.5, 0.110), (0.5, 0.190), arrowstyle="-|>",
                                 mutation_scale=6, linewidth=0.5, color=GREY,
                                 linestyle=(0, (3, 2)), zorder=1))

    save(fig, "fig2_architecture.png")


# --------------------------------------------------------------------------- #
# Fig. 3  anomaly pipeline
# --------------------------------------------------------------------------- #
def fig3():
    fig, ax = canvas(6.4, 3.55)

    bw, bh, gap = 0.315, 0.100, 0.046
    lx, rx = 0.175, 0.735

    left = ["hourly meter reading",
            "per-meter baseline b(m,h)\nhour-of-week and hour-of-day medians",
            "robust z-score against s(m)\nMAD scale with a floor"]
    cy = 0.905
    left_y = []
    for t in left:
        box(ax, lx, cy - bh / 2, bw, bh, t, fs=6.5)
        left_y.append(cy - bh / 2)
        cy -= bh + gap

    gx, gy = lx, cy - 0.075
    diamond(ax, gx, gy, 0.235, 0.175, "positive residual\nand z > 6?", fs=6.5)

    right = ["flag reading",
             "merge consecutive flags\ninto one episode",
             "episode score with\na persistence term",
             "reason code: spike, overuse, weekend,\nnight, failure, drift, mapping",
             "price the excess with the shared\ntariff and carbon factor",
             "action plan and report"]
    right_y = []
    cy = 0.905
    for i, t in enumerate(right):
        h = bh if i != 3 else bh + 0.022
        box(ax, rx, cy - h / 2, bw, h, t, fs=6.4)
        right_y.append(cy - h / 2)
        cy -= h + gap * 0.62

    for a, b in zip(left_y[:-1], left_y[1:]):
        arrow(ax, [(lx, a - bh / 2), (lx, b + bh / 2)])
    arrow(ax, [(lx, left_y[-1] - bh / 2), (lx, gy + 0.0875)])

    box(ax, lx, 0.075, 0.215, 0.062, "reading not flagged", fs=6.5, face=BAND)
    arrow(ax, [(lx, gy - 0.0875), (lx, 0.106)], label="no",
          lab_xy=(lx + 0.025, (gy - 0.0875 + 0.106) / 2), lab_ha="left")

    arrow(ax, [(gx + 0.1175, gy), (0.495, gy), (0.495, right_y[0]),
               (rx - bw / 2, right_y[0])], label="yes",
          lab_xy=(0.510, gy + 0.055), lab_ha="left")

    for a, b in zip(right_y[:-1], right_y[1:]):
        arrow(ax, [(rx, a - 0.050), (rx, b + 0.050)])

    save(fig, "fig3_pipeline.png")


# --------------------------------------------------------------------------- #
# Fig. 4  episodes by cause
# --------------------------------------------------------------------------- #
def fig4():
    causes = ["Extreme spike", "Sustained overuse", "Weekend anomaly",
              "Night usage", "Equipment failure"]
    counts = [783, 3655, 924, 177, 2]
    energy = [10.86, 3.74, 0.38, 0.18, 0.00]
    shades = ["#3d3d3d", "#6f6f6f", "#949494", "#b4b4b4", "#d5d5d5"]

    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.45),
                             gridspec_kw={"width_ratios": [1.02, 1], "wspace": 0.34})
    y = range(len(causes))[::-1]

    ax = axes[0]
    ax.set_xscale("log")
    ax.barh(list(y), [c - 1 for c in counts], left=1, height=0.62,
            color=shades, edgecolor="none")
    for yi, c in zip(y, counts):
        ax.text(c * 1.28, yi, f"{c:,}", va="center", ha="left", fontsize=6.4)
    ax.set_yticks(list(y))
    ax.set_yticklabels(causes, fontsize=6.9)
    ax.set_xlim(1, 9000)
    ax.set_xlabel("episode count (log scale)", fontsize=7)
    ax.set_title("(a) episodes", fontsize=7.2, pad=4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.4)

    ax = axes[1]
    ax.barh(list(y), energy, height=0.62, color=shades, edgecolor="none")
    for yi, e in zip(y, energy):
        ax.text(e + 0.22, yi, f"{e:.2f}", va="center", ha="left", fontsize=6.4)
    ax.set_yticks(list(y))
    ax.set_yticklabels([])
    ax.set_xlim(0, 12.8)
    ax.set_xlabel("excess energy (GWh)", fontsize=7)
    ax.set_title("(b) excess energy", fontsize=7.2, pad=4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.4)

    save(fig, "fig4_episodes.png")


# --------------------------------------------------------------------------- #
# Fig. 5  excess energy by meter
# --------------------------------------------------------------------------- #
def fig5():
    meters = ["BLDG-008", "BLDG-009", "BLDG-001", "BLDG-005", "BLDG-004",
              "BLDG-003", "BLDG-007", "BLDG-006", "BLDG-002"]
    vals = [2.05, 1.94, 1.83, 1.77, 1.71, 1.65, 1.51, 1.35, 1.35]

    fig, ax = plt.subplots(figsize=(6.2, 2.55))
    y = list(range(len(meters)))[::-1]
    ax.barh(y, vals, height=0.6, color="#4a4a4a", edgecolor="none")
    for yi, v in zip(y, vals):
        ax.text(v + 0.04, yi, f"{v:.2f}", va="center", ha="left", fontsize=6.5)
    ax.set_yticks(y)
    ax.set_yticklabels(meters, fontsize=6.9)
    ax.set_xlim(0, 2.35)
    ax.set_xlabel("excess energy over the reference period (GWh)", fontsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.5)
    ax.grid(axis="x", color=LIGHT, linewidth=0.5, zorder=0)
    ax.set_axisbelow(True)

    save(fig, "fig5_by_meter.png")


# --------------------------------------------------------------------------- #
# Fig. 6  stage duration
# --------------------------------------------------------------------------- #
def fig6():
    stages = ["Dataset library", "Import", "Schema discovery", "Data quality",
              "Transformation", "Model selection", "Anomaly detection",
              "Forecast", "Action plan", "Report"]
    vals = [0.0, 5.2, 4.9, 3.6, 31.6, 82.4, 72.4, 17.1, 1.4, 1.2]

    fig, ax = plt.subplots(figsize=(6.2, 2.75))
    y = list(range(len(stages)))[::-1]
    ax.set_xscale("log")
    widths = [max(v - 1, 0.06) for v in vals]
    ax.barh(y, widths, left=1, height=0.6, color="#4a4a4a", edgecolor="none")
    for yi, v in zip(y, vals):
        ax.text(1 + max(v - 1, 0.06) + (0.10 if v > 1 else 0.14), yi,
                f"{v:.1f}", va="center", ha="left", fontsize=6.5)
    ax.set_yticks(y)
    ax.set_yticklabels(stages, fontsize=6.9)
    ax.set_xlim(1, 260)
    ax.set_xlabel("stage duration (seconds, log scale)", fontsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.5)

    save(fig, "fig6_stages.png")


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
