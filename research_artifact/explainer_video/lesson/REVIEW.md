# REVIEW — contact-sheet rounds (lesson rebuild)

Each round: render the beat stills / contact sheet, look at every frame as a newcomer would, log what fails
the lesson rules (one idea, question → show → takeaway, terms defined, honest badges, 3D that teaches), fix, re-render.

## Round 0 — style frames + chapters 1–4 sheet, first 3D stills (out/sheet-r0-ch1234.png, out/r0-*.png, out/r0-ch5.png, out/r0-ch67.png)

Grid data at the time: 17–28 of 154 simulations (gaps filled from nearest row, prototype only).

| # | where | finding | fix |
|---|---|---|---|
| 0.1 | ch 4 d2 chart | scale labels (+1 / −1) sat outside the chart, collided with the curve label; "0" label sat on the line | labels moved inside at CX0+12; zero label below the line |
| 0.2 | ch 5–6 measured surface | almost all of it painted SIGNAL orange: every point below 0 got full tint, so "orange = better" carried no information | graded tint (full only near the best loss −0.30), and a legend "ORANGE = BETTER THAN VOYAGER (LOSS < 0)" on every measured-surface frame |
| 0.3 | ch 5–6 relief | loss range −0.30…+0.07 drawn on a −0.35…+1.7 scale: the surface looked flat, the skirt was thicker than the relief | height scale ×2.7; loss above +0.1 squashed (tanh) so penalties stay on screen; axis ticks keep the true values and the top tick reads "WORSE ↑" |
| 0.4 | ch 5–6 tuning axis | the interesting part (±0.03°) occupied 8 % of the width; the measured valley was a sliver | asinh-stretched axis around 0 (ticks labelled −0.3° … +0.09°, axis title says "STRETCHED NEAR 0") |
| 0.5 | ch 5 e1/e2 side view | the line chart was small in frame | camera dist 4.3 → 3.3 for the side view |
| 0.6 | ch 5 t5, ch 6 all | surface and walls clipped at the right edge | camera dist +20–25 %; ribbons (f5) get their own wider camera |
| 0.7 | ch 6 f5 ribbons | loss axis ran off the top of frame | dedicated camera, ×1.22 distance |
| 0.8 | ch 7, 8, 10 terrain | terrain filled the frame, cut at top/right and ran under the left text column / ledger | terrain camera dist ×1.4, cx 1280 |
| 0.9 | ch 8 h3 | "donor" term tag overlapped the ledger header | term moved below the ledger (y 860) |
| 0.10 | ch 9 i4 race | race chart drawn over the dimmed waterfall; no y scale; endpoint labels collided | INK panel behind the chart, ±0.5 / −0.4 ticks, "LOWER = BETTER", final values printed at line ends |
| 0.11 | ch 9 i3 | gap bracket endpoints unlabelled | "TYPICAL N +0.447" and "CASE 6 −0.569" labels; squeeze bracket says "polishing cannot close the gap" |
| 0.12 | ch 2 t2 | knob names next to the case-6 values were partly guessed | names now come only from UIFOProblem.optimization_pairs (sim/names.py → case6_pairs.json); blank if not dumped |
| 0.13 | ch 7 g7 | measured line chart empty (SIM-LINE still queued) | re-check in round 1 |
