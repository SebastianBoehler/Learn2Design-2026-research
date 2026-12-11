# Interactive paper

A companion, built in October 2026 for the prize reviewers, to the early draft in `technical_report/main.tex`
(superseded by `technical_report/arxiv/main.tex`). Its statements describe Round 3 evidence as of mid-October; the
official checkpoints before four hours are conservative upper bounds, so its early gaps to rank 1 are bounds. It covers the challenge geometry, the
gap to rank 1, how the method evolved, a recomputed atlas of every endpoint-library design, the
physics ablations, lock accounting, paired candidate panels and the negative results.

Rebuild from frozen inputs (CPU only; no cloud, scheduler or portal access):

```bash
.venv/bin/python docs/explainer/interactive-paper/build_data.py     # evidence.json, seconds
.venv/bin/python docs/explainer/interactive-paper/build_atlas.py    # atlas.json, ~20-40 min CPU
.venv/bin/python docs/explainer/interactive-paper/bundle.py         # dist/index.html, single file
```

| File | Role |
|---|---|
| `index.html`, `paper.css` | Page structure and styles (inlined by `bundle.py`) |
| `grid.js` | Topology decoder and 3×3 grid renderer; hot-arm and circulator analysis |
| `charts.js`, `app.js` | d3 charts and section logic |
| `content.js` | Curated values transcribed from receipts; each block names its source |
| `evidence.json` | Official Round 3 board (other teams by rank only), local C/C2 curves, paired panels |
| `atlas.json` | 335 library designs: stored loss, recomputed loss, feasibility, carrier power per element, parameters |

Publish `dist/index.html` with `evidence.json`, `atlas.json` and `media/<clip>.mp4` mapped from
`video/explainer/`. Inputs: `run_data/official_round3/1dc4d6e7d0ff/round3/`,
`run_data/overview-20261013-evening/inputs/`, and the L package library
`run_data/day-review-20261011/variants/malL-c2-lib335/package/assets/endpoint_library.json`.
Values in `content.js` that are not recomputed here (ablations, lock accounting, stage numbers) carry
their receipt paths and keep their original evidence scope.
