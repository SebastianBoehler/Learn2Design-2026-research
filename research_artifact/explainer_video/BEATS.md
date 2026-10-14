# BEATS — Learn2Design lesson (16:9, 1920×1080, 30 fps)

> **Oct 14 update:** chapters 1–9 below are current. The old chapter 10 (recap) was replaced by chapters 10–13 (library, first hour, designs that travel, where we stand); their cues live in `studio/narration.py` and their sources in the README table.

Gate 2. One row per narration cue. Layout: the text column sits on the left (x 110–720), with the cue headline, term tags and the ledger.
The stage sits on the right (2D chart or 3D). The provenance badge is at the bottom left. The chapter question stays under the chrome.
The takeaway band (the bottom third) carries the spoken takeaway. Silent ladder cards sit between chapters.
3D = the own skia engine (`studio/g3d.py`): perspective, painter-sorted textured triangles, a fixed world light,
contour lines baked into the texture, 2× supersampled. The camera orbits continuously within a chapter and never cuts.

| ch | cue | visual | badge |
|---|---|---|---|
| — | open | "Learn2Design" / "a lesson from zero" | — |
| 1 | q1 | title card 01 + question | — |
| 1 | a1 | black-hole pair spirals in (chirp), ripple rings expand · term GRAVITATIONAL WAVE | STD |
| 1 | a2 | space grid + ring of dots breathe (stretch ↔ / squeeze ↕), "hugely exaggerated" | STD |
| 1 | a3 | breathing shrinks to invisible; ruler: "arm: kilometres" vs "change: far smaller than an atom" | STD |
| 1 | t1 | takeaway band | — |
| 2 | b1 | L interferometer draws on: laser → beam splitter → two arms (light flows as moving dashes) · term INTERFEROMETER | STD |
| 2 | b2 | end mirrors return the beams; detector "DARK · beams cancel" | STD |
| 2 | b3 | one arm stretches, the other squeezes; detector flickers | STD |
| 2 | b4 | dials appear on parts: POWER, REFLECTIVITY, TUNING, LENGTH · term KNOB | RULE |
| 2 | b5 | L folds into the hidden 3×3 grid + boundary; ~200 dial ticks; counter · term LAYOUT | RULE |
| 2 | b6 | ten layout tiles × 4 h clocks; "We submit the search." | RULE |
| 2 | t2 | a design as a list: the first real values of the case-6 design scroll by | MEAS |
| 3 | c1 | jitter trace hides a faint wave · term NOISE | SCH |
| 3 | c2 | jitter settles into a noise-vs-frequency curve on a log axis (20 Hz rumble → 5 kHz hiss) · term FREQUENCY | SCH |
| 3 | c3 | dashed Voyager curve · term VOYAGER | SCH |
| 3 | c4 | our curve dips below Voyager mid-band; the part below turns orange (colour rule) | SCH |
| 3 | t3 | takeaway | — |
| 4 | d1 | 50 log-spaced sample stems on both curves; counter 50 | RULE |
| 4 | d2 | morph to the MEASURED per-frequency log-ratio of run w1-c0-N; scale legend +1 / 0 / −1 · term LOG10 | MEAS |
| 4 | d3 | zero line = VOYAGER; below zero tinted | MEAS |
| 4 | d4 | 50 values collapse to the mean; "loss = mean + power penalty" · term LOSS | RULE |
| 4 | d5 | +0.438 counter, "≈ 2.8× noisier than Voyager" | MEAS |
| 4 | t4 | takeaway | — |
| 5 | e1 | **3D**, near side-on: the s = 1.0 row of the measured slice; 14 dots land one by one · term SIMULATION | GRID |
| 5 | e2 | line joins the dots; "the design · −0.305" marker at the valley floor (orange: below Voyager) | GRID |
| 5 | e3 | **morph:** camera rises and orbits while the line extrudes along knob 2 (all lasers × 0.5…1.2) into the surface · term LANDSCAPE | GRID |
| 5 | e4 | all 154 simulated vertices pop as dots; counter; orbit continues | GRID |
| 5 | e5 | surface shrinks onto a hedgehog of 184 axes (3D, rotating) · counter "184 directions" | RULE |
| 5 | e6 | two axes light up; the slice plane through them carries the surface · term SLICE | RULE |
| 5 | e7 | "Real knobs, two at a time." · "no learned latent space · no hidden map" | RULE |
| 5 | t5 | takeaway over the slowly orbiting surface | — |
| 6 | f1 | surface again; bound ranges list (reflectivity 0…1, tuning ±360°, power 0…200 W, length 0.1…4000 m) · term BOUND | RULE |
| 6 | f2 | **walls rise:** tuning wall at 360° (+0.092° from the design) | GRID |
| 6 | f3 | **walls rise:** power wall along the measured feasibility edge; infeasible ground hatched | GRID |
| 6 | f4 | a marker walks the δ = 0 row up in power: loss falls to the wall, jumps one step past it (measured readouts) | GRID |
| 6 | f5 | 13 measured r3diag laser cuts as 3D ribbons; the ×1.1 column hollow on all 13; "13 designs · 117 simulations" | MEAS |
| 6 | t6 | takeaway | — |
| 7 | g1 | **3D SCHEMATIC terrain rises**; a walker with a downhill arrow · term GRADIENT | SCHMAP |
| 7 | g2 | walker steps downhill: step → simulate → feel → repeat | SCHMAP |
| 7 | g3 | start A rolls into a small basin; "stuck" ring · term LOCAL MINIMUM | SCHMAP |
| 7 | g4 | start B reaches the deep basin (orange); the camera orbits to reveal the ridge between them · term BASIN | SCHMAP |
| 7 | g5 | the plateau is highlighted; a walker creeps · term PLATEAU | SCHMAP |
| 7 | g6 | 2D overlay: measured nudges ×(1+10⁻⁶): reflectivity +4.52, tuning +0.82, mass/length/power/squeeze ≈ 0 | FAM |
| 7 | g7 | 2D overlay: measured straight-line cut between two real case-5 designs (0.402 → 0.122): a ridge in between | LINE |
| 7 | t7 | takeaway | — |
| 8 | h1 | same terrain; random dots rain; ledger "Random search 4.8" | MAPSC |
| 8 | h2 | one path into the nearest dip; ledger "Adam 1.1" | MAPSC |
| 8 | h3 | 16 donors drop onto the terrain; 16 chains descend · term DONOR | MAPSC |
| 8 | h4 | chains settle on the plateau; ledger "N 0.179 (R2)" | MAPSC |
| 8 | h5 | micro-steps circle in place; ledger "polish +0.001…0.005" | MAPSC |
| 8 | h6 | shakers scatter; one chain leaves the deep basin (dashed); ledger "unfreeze +0.064 · triangle +3.7" | MAPSC |
| 8 | h7 | a population cloud, mostly greyed; restarts land on the plateau; ledger "GADE 1.43…3.17 · restarts −0.011" | MAPSC |
| 8 | t8 | all paths overlaid; the deep basin is untouched | MAPSC |
| 9 | i1 | **3D measured waterfall:** 11 per-frequency ribbons over a Voyager zero plane; the ≥190 Hz band marked; "+0.447" | MEAS |
| 9 | i2 | the case-6 ribbon rises in front, orange below zero; "−0.569" | MEAS |
| 9 | i3 | gap bracket 1.02 vs a perfect-squeeze bracket 0.5 | MEAS |
| 9 | i4 | race at 15/30/60 min: winner / rank 2 / N | OFF |
| 9 | i5 | round cards: R2 0.178576 · 10/60 and R3 0.179 · 17/67 | OFF |
| 9 | t9 | takeaway | — |
| 10 | j1–j2 | the ladder of nine takeaways climbs, step by step with the voice | — |
| 10 | j3 | schematic terrain returns; a wide ring of starts; one lands in the deep basin | SCHMAP |
| 10 | j4 | start-probe bars: N's own 16 starts 0.538 vs wider pool 0.330 (200 steps), N 4 h 0.394 | REPO |
| 10 | j5 | date plate 15.10.2026 AoE | RULE |
| 10 | t10 | end card | — |

## Motion rules (kept from the longform style guide, cleaned up)

- Palette: INK #0E0E0C ground, PAPER #ECE6D8, STONE #8C887E, HAIR #3A3934. **SIGNAL #FF5A26 only for loss < 0 (better than Voyager) and the deep basin.**
- Type: Instrument Serif for headlines and takeaways, Inter for body and definitions, IBM Plex Mono for labels, numbers and badges.
- Headlines use a masked word rise (out-expo 0.42 s). Labels snap in 5 frames. Nothing pops without easing.
- 3D camera: azimuth drifts at a constant 3–6°/s inside a chapter, with keyframed elevation and distance eased by in-out sine. One light fixed in world space.
- Text column ≤ 610 px wide. At most one headline, one term tag and one data readout on screen at a time.
- Every cue has a badge.
