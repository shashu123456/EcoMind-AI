# Figures and diagram sources

All six figures in the manuscript are now drawn from code, at 600 dpi, in one consistent style (Times New Roman, thin rules, restrained greys), so they print cleanly and look like a set.

| File | Figure | How it is drawn |
|---|---|---|
| `paper_build/figures_new/fig1_workflow.png` | Fig. 1 | `paper_build/make_figures.py::fig1` |
| `paper_build/figures_new/fig2_architecture.png` | Fig. 2 | `make_figures.py::fig2` |
| `paper_build/figures_new/fig3_pipeline.png` | Fig. 3 | `make_figures.py::fig3` |
| `paper_build/figures_new/fig4_episodes.png` | Fig. 4 | `make_figures.py::fig4` (matplotlib bar panels) |
| `paper_build/figures_new/fig5_by_meter.png` | Fig. 5 | `make_figures.py::fig5` |
| `paper_build/figures_new/fig6_stages.png` | Fig. 6 | `make_figures.py::fig6` |

Every plotted value is the value already reported in the paper (Table II, Table III, Table IV, Sections VI, VIII and IX). Nothing was re-measured or estimated.

```bash
python paper_build/make_figures.py     # rewrites all six PNGs
```

## Mermaid sources for Figs. 1–3

The three process diagrams are also kept as Mermaid source, so the flow can be edited in text form:

| File | Figure |
|---|---|
| `paper_build/mermaid/fig1_workflow.mmd` | Ten-stage workflow, phase gate, four decision stages |
| `paper_build/mermaid/fig2_architecture.mmd` | Browser → API → services → storage, with contracts |
| `paper_build/mermaid/fig3_anomaly_pipeline.mmd` | Reading → baseline → score → episode → reason code → cost → action |

The manuscript uses the matplotlib versions rather than Mermaid output, for a measured reason: Mermaid lays an 8–11 node chain out as a very tall column (measured 283 × 1516 px for Fig. 1, 360 × 1718 px for Fig. 3), which at the 6.0 in these figures occupy in the paper would be 20–33 in tall; forcing a horizontal layout flattens it into a 2455 px strip whose labels print below 3 pt. The Mermaid files remain the quickest way to edit the logic, and a re-render can be dropped in if you prefer their plain box style.

```bash
# render a Mermaid source
npx -y @mermaid-js/mermaid-cli -i paper_build/mermaid/fig1_workflow.mmd \
  -o fig1.png -w 2400 -b white

# or use a hosted renderer
curl -s -X POST -H "Content-Type: text/plain" \
  --data-binary @paper_build/mermaid/fig1_workflow.mmd \
  https://kroki.io/mermaid/png -o fig1.png
```

## Rebuilding the document

```bash
python paper_build/build_docx.py 1 EcoMind_AI_IJEDR_Paper.docx           # A4, single column (main file)
python paper_build/build_docx.py 2 EcoMind_AI_IJEDR_Paper_TwoColumn.docx # US Letter, two columns
```

The builder reads `paper_build/paper_final.txt`, so text edits go into the three `paper_final_part*.txt` files, which are concatenated into that file:

```bash
cat paper_build/paper_final_part1.txt paper_build/paper_final_part2.txt \
    paper_build/paper_final_part3.txt > paper_build/paper_final.txt
```
