# Arcade trailer: beat-to-source table

Written October 21, 2026, under the SPRIND embargo, which lifted December 11, 2026. Beats 5–6 use
post-competition results; the method-only cut leaves them out.

Renders (720p previews): `arcade-trailer-full-preview.mp4` (beats 0–7, 76.9 s) and `arcade-trailer-method-preview.mp4`
(beats 0–4 and 7, 59.0 s). Code: `arcade.py`, `arcade_tts.py`, `arcade_audio.py`, `studio/arcade_*.py`.
Rebuild: `CUT=full|method` with `arcade.py video`, `arcade_audio.py`, then an ffmpeg mux (see the README).

The landscape, the ball paths, the valley shapes, the 26 mini landscapes and the timing inside each beat are
**schematic** (drawn, not measured). Only the counts, fractions and results on screen or in the voice are from sources.
"Report" means `technical_report/submission-20261104/report.tex` (the emailed report, in git history at `3869c68e9`); "Fig. 1" is its `fig_landscape` from `figures.py`.

| Beat | On screen / voice | Kind | Source |
|---|---|---|---|
| 0 Cold open | One ball rolls into the nearest valley and stays | Schematic | Report Sec. 3, "From breadth to depth": refining one incumbent only explores the valley the ball started in |
| 0 Cold open | "120 experiments later", same valley | Measured count, rounded | `docs/research/2026-10-06-strategic-review.md` ("all ~120 experiments used sigmoid/logit coordinates"); "same valley" is the metaphor for report Sec. 3 ("the first agent loop kept narrowing the path"); the 120 re-run trails are drawn |
| 1 Drop | About two hundred balls from a library of solved designs | Real setting | Report Sec. 2, "Endpoint library" (800 entries: 278 designs and their rotations) and "Audition" (up to 203 transplants plus random starts) |
| 2 Audition | Three rounds, 219 → 96 → 32 → 16 | Real setting | Fig. 1 panel 2 and report Sec. 2, "Audition" (three successive-halving rounds, 16 chains) |
| 3 Commit | Commit at 33 % of the budget, two deepest valleys, fresh momentum | Real setting | Report Sec. 2, "Committed refinement" (from 33 %, up to two lineages, optimizer moments restarted); Fig. 1 panel 3 |
| 4 Split | At 75 % a leader (fixed step size) and an annealing copy (step size decays to zero) | Real setting | Report Sec. 2, "Committed refinement"; Fig. 1 panel 4 |
| 4 Split | "Copy wins 12 of 13, by 0.007 on average" | Measured | Report Sec. 2 ("better than the leader in 12 of 13 runs, by 0.007 on average"); `STATUS.md` Oct 16 13:15 |
| 5 Power-up (post-competition) | "13–21× faster solver" | Measured | Report Sec. 5, "An exact, faster solver" (13–21 times the reference throughput on an H100) |
| 5 Power-up (post-competition) | "Same method and clock, about 5× the evaluations: −0.419 → −0.497" | Measured, not retained | Report Sec. 4, "What we learned" (paired Δ −0.079, SE 0.022, 9 of 10; the faster solver also corrects small reference errors, so speed and accuracy are not yet separated). The per-run files of this October 17 run are not retained ([claim ledger](../../../docs/publications/preprint-202612/claim-ledger.md) C1); the retained October 26 rerun gives −0.419 → −0.581 with about 13× the evaluations, deeper on all ten |
| 6 New worlds (post-competition) | 26 of 26 frequency bands deeper than GraviTune's best design, preliminary | Measured, preliminary | Report abstract and Sec. 5, "Deeper designs across bands" (Fig. `fig_bands`); not all sweep endpoints re-verified |
| 7 End card | "Drop wide. Keep the deep ones. Go to the bottom." | Summary | Report Sec. 3, "From breadth to depth" (the author's picture) |

Voice: Maya1 (Apache-2.0) generated locally, sped up 1.2× with pitch kept. Score and sound effects are
synthesized in `arcade_audio.py`; nothing is sampled or downloaded.
