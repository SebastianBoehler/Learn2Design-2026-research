# A1 workshop poster (610 × 850 mm)

Rebuild of the owner-approved A1 poster. The original build sources were lost with a session
scratchpad; the reference is `../poster-A1-preview-20261128.png` (1201 × 1674 px). Text, numbers and
layout are transcribed from that preview. Where a recovered script disagreed, the preview won.

## Outputs
- `poster.pdf`: 610 × 850 mm vector PDF. Text and figures 1–4 and 6 are vector; the Figure 5 terrain
  renders are 600 dpi PNGs with vector marks on top.
- `poster.png`: preview, 2400 px wide.
- `test-print-A4-34pct.pdf`: the poster scaled to 34 % and centred on A4, for legibility checks.

## Build
```
python3 fig3d_a1.py   # only when the 3D panels change; writes assets/fig5_*.png + fig5_anchors.json
python3 build.py      # poster.html -> poster.pdf, poster.png, test print
```
Requires Google Chrome (driven by Playwright, channel "chrome"), `pdftoppm`, `pypdf` and `qrcode`.
The fonts (Source Serif 4, Source Sans 3) come from Google Fonts and three.js 0.160.0 from jsdelivr,
so the build needs network access.

| file | content |
|---|---|
| `template.html` | page; every block sits at the position measured on the preview (mm) |
| `common.py` | colours, SVG helpers, optical-component glyphs |
| `figs_left.py` | Figure 1 (task) and Figure 2 (transplant, resonance lock) |
| `figs2d_a1.py` | Figure 3, the four pipeline stages as 1D loss curves (recreated, original lost) |
| `figs_right.py` | Figure 4 (official checkpoints) and Figure 6 (gap bar) |
| `fig_uifo.py` | Figure 7: our showcase design in the organizers' UIFO style (beam width ∝ log power, idle parts faded) |
| `design_data.py` → `data/design.json` | Reference-simulator evaluation of the showcase design (loss, ASD for Fig 1b, powers, ablations); run with the repo `.venv` |
| `fig3d_a1.py`, `scene.js` | Figure 5 low-poly landscapes (recreated, original lost) |
| `assets/` | logos converted unaltered from `docs/poster/assets/*.pdf` with `pdftocairo -svg`, photo, renders |

## Differences from the preview
- Figure 5: the recovered `scene.js` had no start/stop/restart swarm, and `r3d.py`/`compose.py`
  were not recovered. The swarm is reimplemented: same terrain, camera direction, start points and
  coarse/full-grid patch. Individual ball, × and arc positions differ in detail. `bestNear` steers the
  restarts to the central basin, as in the preview.
- The Figure 3 curves follow the preview's shapes closely but not pixel for pixel.
- The QR codes encode the given URLs. Their module patterns differ from the preview's.
