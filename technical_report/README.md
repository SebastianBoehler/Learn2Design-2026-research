# Learn2Design technical report

The current technical report is [`arxiv/main.tex`](arxiv/main.tex) (build with `make` in `arxiv/`). The report
emailed to the organizers for judging on October 29 is in git history at commit `3869c68e9`
(`submission-20261104/`); [`claim_audit.md`](claim_audit.md) and [`citation_audit/`](citation_audit/README.md)
audit that version. [`competition_figures/`](competition_figures/) holds the data module the competition figures,
the story explainer and the number registry read. `draft-20261021/` is an earlier draft.

The rest of this file describes `main.tex` and `sections/`: an early working draft with evidence through
October 6, 2026, written when N366 was the current submission. It is superseded by `arxiv/main.tex` and kept
as a record; its status statements describe early October.

## Build

```bash
cd technical_report
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The Makefile provides equivalent `make` / `make current-figures` targets. On this
Mac, the system `make` wrapper is currently blocked by an unaccepted Xcode licence;
the direct Python and LaTeX commands above were verified without changing it.

The compiled `main.pdf` is tracked as a reviewable checkpoint; auxiliary LaTeX
products are ignored. `make clean` also removes the compiled PDF locally.

## Update discipline

1. Never add a live or partially synchronized experiment to the results table.
2. Reconstruct numerical claims from frozen gate JSON, not chat or W&B summaries.
3. State topology seeds, scored duration, evidence class, and candidate direction.
4. State the candidate's actual horizon. A short negative gate is not a four-hour
   family rejection; mechanism activation and full-budget performance are separate.
5. Replace the draft method/status paragraph only after the final submission
   candidate and clock interpretation are frozen.

That draft started from **selected verified evidence through September 22, 2026**, retaining
the four-page limit. It combines the historical reset motivation with complete
Native / Fixed+Adam / BASIN / QN comparisons on development topologies423/424.
This is not an exhaustive update of the immutable EXP076 research snapshot.
The previous compiled draft and source are retained in
`history/pre-20260922-draft/`; older sections remain available but are not included
in the revised main document.

Regenerate current figures and the table from retained, hash-verified curves:

```bash
uv pip install --python ../.venv/bin/python -r requirements-figures.txt
../.venv/bin/python scripts/plot_current_results.py
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

This uses the project `.venv` and performs no simulator evaluations or cluster
operations. The local raw verification packet and controls must be available.
`figures/architecture_anytime.{pdf,svg,png}` is measured; `search_reasoning` is an
explicitly illustrative analytic toy landscape. Curve data, source fingerprints,
and figure/table hashes live beside the exports. The reader page is the static
`run_data/architecture-search/search-view-20260922/index.html`; the rejected 3D
view is archived under its `archived-3d/` directory.

## Figure design and continuation

The current two main figures use `tueplots==0.2.4` for publication sizing and
font hierarchy, with the restrained blue/green/red/neutral palette and minimal
axes inspired by [figures4papers](https://github.com/ChenLiu-1996/figures4papers).
See also [tueplots](https://github.com/pnkraemer/tueplots). The scripts and conceptual
layout are our own; no example data or measured trajectories were imported.

- Shared style: `../lab/search_view/publication_style.py` (6.55-inch print width).
- Measured figure: `../lab/search_view/paper.py`; two matched-scale panels,
  exact step curves, and direct labels for the lowest endpoint on each case.
- First-hour and full-range views are separate companion figures in the reader.
- Concept figure: `scripts/plot_search_reasoning.py`; analytic contour geometry,
  proposal branches, optimizer state, feasibility and archive feedback.
- PDF/SVG exports are vector; PNG previews are 300 dpi. SVG text remains editable.
- Complete provenance: `figures/current-evidence-manifest.json` and the reader's
  manifest. Preserve the curve data and evidence limits when adjusting appearance.

This is a local paper/figure task, separate from experiment execution and
monitoring. A future task can start from these files; it should read `../STATUS.md`
for current operational state rather than assume this paper includes newer runs.

## Teaching supplement

The [guided concept lab](../docs/explainer/concept-lab/) and its
[standalone narrative](../docs/explainer/concept-lab/README.md) explain the physical task,
bounded search, feasibility, Adam memory, reset fork, and evidence hierarchy. The
generated `figures/concept-*` SVG/PDF/PNG files are schematic teaching figures,
not measured UIFO landscape reconstructions.

The [September 25 visual field note](../docs/research/2026-09-25-followup-visual-explainer.md)
uses the paper's search picture, two new schematic landscapes and a meta-learning
diagram to explain the running F/P and H/N contrasts. It is a companion draft, not a new result
section in this four-page report.
Its [LaTeX source](followup_explainer.tex) and [five-page PDF](followup_explainer.pdf)
also explain the outer meta-learning policy question. Rebuild that note with
`latexmk -pdf -interaction=nonstopmode -halt-on-error followup_explainer.tex`.
