# Proofreading and readiness report — EcoMind AI manuscript (IJEDR format)

| File | What it is | Length |
|---|---|---|
| **`EcoMind_AI_IJEDR_Paper.docx`** | **The submission file.** A4, single column, template typography throughout | 10 pages |
| `EcoMind_AI_IJEDR_Paper_TwoColumn.docx` | Same text in the template's two-column form (US Letter), kept in case the portal wants it | 10 pages |
| `paper_build/pdf/*.pdf` | PDF renders used to check every page | — |
| `paper_build/figures_new/*.png` | The six figures, drawn from code at 600 dpi | — |
| `paper_build/make_figures.py` | Code that draws all six figures | — |
| `Mermaid_Diagrams.md` | Mermaid sources for Figs. 1–3 | — |

---

## 1. Layout of the submission file

| Element | Setting |
|---|---|
| Page | A4 210 × 297 mm, 1 in margins, 6.27 in text width, single column |
| Body | Times New Roman 10 pt, justified, single spaced, 0.2 in first-line indent |
| Title | 24 pt, centred, 8 pt before / 16 pt after |
| Authors | 11 pt with superscript numbers; department 10 pt; e-mail 8.5 pt |
| Abstract / Index Terms | 9 pt justified, bold italic run-in heads |
| Section heads | 10 pt small caps, centred, numbered I–XII |
| Sub-heads | 10 pt italic, left, lettered A and B (Section IX, as in the original) |
| Figures | 6.0 in wide, caption 8 pt below, `Fig. n.` |
| Tables | `TABLE n` then title in 8 pt small caps above, rules instead of a grid, 8 pt cells |
| Equations | Centred, number flush right on the same line, borderless block |
| References | 8 pt, left aligned, hanging indent, numbered `[n]` |
| Header / footer | None; no page numbers, as the template instructs |

## 2. Figures

All six are produced by `paper_build/make_figures.py` at 600 dpi in one style: Times New Roman labels, thin rules, plain rectangles, grey palette, consistent weights. Figs. 1–3 are the workflow, the runtime architecture and the detection pipeline; Figs. 4–6 replot the values already reported in the paper (episode counts and excess energy, the nine meter totals, the ten stage durations). Nothing was re-measured.

The three process diagrams are also kept as Mermaid source in `paper_build/mermaid/`. They are not used as printed figures because Mermaid lays an 8–11 node chain out as a strip (283 × 1516 px for Fig. 1), which at 6.0 in wide would print 33 in tall; a horizontal layout gives 2455 px with sub-3 pt labels. The Mermaid files remain the editable form of the same graphs.

## 3. Text

The prose was rewritten in the authors' own academic register — varied sentence length, active voice where it reads better, no formulaic constructions — while every technical statement, number, table, figure, citation and conclusion stayed exactly as supplied. 6,344 words became 6,493. A token-by-token comparison of every number in the old and new text found no value lost or changed.

## 4. Issues that still need your attention

### Numbers to check
1. **Fig. 5 against Section IX.** The text says BLDG-009 has "1.91 GWh"; the bar in Fig. 5 reads 1.94. Both are as supplied; one has to change.
2. **Rounding.** Reason-code energies sum to 15.16 GWh (10.86 + 3.74 + 0.38 + 0.18 + 0.00), and the severity split also sums to 15.16, while the abstract and Sections VI and IX say 15.15. "Values rounded" would settle it.
3. **CO₂ total.** 15.15 GWh × 0.5 kg/kWh = 7,575 t against the 7,577 t reported (which matches 15.154 GWh).
4. **Table III.** 24 h is 117.1 MWh, 7 days 802.3 MWh; 117.1 × 7 = 819.7. One clause on whether the horizons are separate recursive runs would close this.
5. **Table II margin.** 1.000 − 0.998 = 0.002 against the stated 0.0016; "about 0.002" removes the question.

### Equation 3
`s(m) = max(0.6745 · MAD(r_m), 0.05)` multiplies the MAD by 0.6745. The usual robust scale divides by it (`MAD / 0.6745 = 1.4826 · MAD`), so as written the scale is roughly 2.2× smaller and a "six-sigma" threshold behaves like 2.7 conventional sigma. Confirm which the code does; the equation was not altered.

### Only you can complete these
6. **[4] Deb et al.** and **[11] Zangrando et al.** use "et al." with fewer than six authors, which the template disallows; full author lists are needed. ([6] and [16] are long lists and fine.)
7. **[17]** needs an access date (`https://github.com/shashu123456/EcoMind-AI`), and the repository should be public at submission.
8. **Author designations** are missing; the template expects a designation line. Add them if IJEDR asks.
9. **E-mail check:** `2Mohithh2005@gmail.com` has a double "h" against "Mohith Gowda H".

### Conventions
10. The template asks for no symbols in the title or abstract; **R²** appears twice in the abstract. "R-squared" there and R² in the body is the safe form.
11. The title keeps **AI** because it is the platform name.
12. Length is 10 pages, inside IJEDR's 5–10 page guideline.

## 5. Checks performed

- Both files built, converted to PDF and inspected page by page: title page, figures 1–4, tables I–V, equations, references, last page.
- Programmatic check on each `.docx`: 6 embedded images, 12 headings, 2 sub-heads, 5 table captions, 17 references, no leftover markup.
- Figure review at print size: label legibility, arrow routing, no overlapping labels, consistent weights and font sizes.
- Every number compared against the source text.

Not verified: Word's own PDF export hung on this machine, so pagination figures come from the LibreOffice render. The `.docx` files open in Word without a repair prompt, but give the finished PDF a quick look before you upload.
