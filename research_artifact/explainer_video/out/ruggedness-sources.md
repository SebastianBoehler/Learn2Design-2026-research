# Ruggedness dial: sources

Written October 25, 2026, under the SPRIND embargo, which lifted December 11, 2026.

The landscape in the segment and in `ruggedness-dial.html` is a **schematic toy** (`studio/rg_land.py`, mirrored in the
HTML's MODEL block). Each preset is tuned so the toy's cold-start share sits near the measured rate. The toy's own share
moves in steps (whether a wall closes over the best hole), so the synthetic-market preset gives under 1 % against the measured 2 %. The toy shows the mechanism, not
those problems' real landscapes. The cold-start share means the share of independent cold runs that reach ("lock" into)
the best known basin under each campaign's own lock rule.

| Problem | Measured cold-start share | Donors help | Source |
|---|---|---|---|
| Photonic demux, 20 nm (~25k smoothed pixels) | 1.00 (interim, 130/160 runs) | no room (library 1.00 too) | commit `af69121c`, `lab/transfer/o2_photonics/runs/grid20/`, fable-log Oct 24 |
| Quantum-optics graphs (PyTheus-type) | 0.842 | no (library +0.058, wrong-way sign test) | `docs/research/2026-10-20-o3-pytheus-result.md` |
| Photonic demux, 40 nm (6.4k) | 0.825 | yes, +0.175 lock (benchmark grid only; no 10 nm survival) | `docs/research/2026-10-21-o2-photonics-result.md` |
| esQueranto quantum light (19) | 0.533 (120 runs) | yes, library 1.00 | `lab/transfer/o4_esqueranto/campaign/final-20261023.json` |
| Synthetic market (84) | 0.021 | yes, +0.292 lock | `docs/research/2026-10-21-f2-market-result.md` |
| Interferometers, deep basin (~190) | ≈ 0 in 2 h | decisively; no breadth trick closed the gap | `docs/research/2026-10-25-zero-shot-result.md` |

Physics lines: phases as e^{iφ} and Airy-shaped cavity resonances are textbook. The about 3 fm tolerance of the deepest designs
was supplied by the parent session's brief. "Roughly two proton widths" uses a proton diameter of about 1.7 fm.
The twist (O2 at 40 nm vs O3 have nearly the same cold-start share but opposite transfer outcomes) is stated in the O2 result note.
