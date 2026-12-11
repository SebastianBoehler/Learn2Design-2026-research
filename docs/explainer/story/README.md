# Story page: the challenge, explained with clips and interactive scenes

Written from the report emailed to the organizers on October 29, 2026; the SPRIND embargo lifted December 11. The
current account of the entry and the follow-up experiments is `technical_report/arxiv/main.tex`. Act VI's solver bars
come from an October 17 run whose per-run files are not retained.

One scrolling page in six acts. Each section pairs a clip from our explainer films with a plain explanation and a
scene to play with:

| Act | Sections | Clips from |
|---|---|---|
| I Why | a ripple in space, the challenge | approach explainer `detector`; lesson chapter 2 |
| II How a detector works | interference, shot noise + radiation pressure + power limits, cavities, squeezing | approach explainer `interfere`, `power`, `cavity`, `squeeze` |
| III The search | knobs, one score, landscape, the trap, the insight | approach explainer beats |
| IV Our method | library, audition, commit, leader + annealing copy | approach explainer beats |
| V Evidence | paired fresh-layout result, everything we tried | approach explainer `result` |
| VI After the deadline | faster exact solver, 26 bands, band transfer | approach explainer `after` |

Every scene carries a tag. **Schematic** scenes use the film's drawn landscape (`core.js` ports
`research_artifact/explainer_video/studio/ex_curve.py`, report Fig. 1) or textbook toy optics, and show no made-up
loss numbers. **Measured** plots read `story.json`, built from the report's own inputs.

## Build and view

```bash
.venv-fig/bin/python docs/explainer/story/build_data.py   # story.json (reuses technical_report/competition_figures/figures.py loaders)
docs/explainer/story/cut_clips.sh                         # media/ (gitignored): one clip + poster per beat, ~25 MB
python3 -m http.server 8766 --bind 127.0.0.1             # from the repo root; open /docs/explainer/story/
```

`cut_clips.sh` needs the rendered films in `research_artifact/explainer_video/out/` (`approach-explainer-full.mp4`
and the lesson master `learn2design-lesson-16x9.mp4`). Beat times come from `studio/ap_script.py` and
`studio/timeline.py`, so re-cut after re-rendering a film.

| File | Role |
|---|---|
| `index.html`, `story.css` | Text, structure and the house look (paper, ink, OURS teal, SIGNAL orange for deep basins) |
| `core.js` | Landscape model, seeded RNG, canvas and SVG helpers |
| `physics.js` | Act II toys: interference, noise vs power with the 3.5 MW wall, cavity build-up, squeezing |
| `search.js` | Hero, knobs, one score, landscape, the trap |
| `method.js` | Library, audition (219 → 96 → 32 → 16), commit, leader + annealing copy, recap |
| `evidence.js` | Measured plots: Round 3 curves and leaderboard, fresh panel, report Table 1, solver, bands, transfer |
| `app.js` | Theme, lazy clips (muted autoplay, captions burned in), act navigation, scene wiring |

Numbers in the prose come from the report emailed to the organizers (git history, `3869c68e9`) or the receipts it cites; the
power limits and cavity facts from `research_artifact/explainer_video/RESEARCH.md` (C13, C83, d2 cut).
