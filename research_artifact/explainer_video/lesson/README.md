# Learn2Design lesson — work in progress

Status: **work in progress**. Design and animation are locked. The final render
is not yet produced. There is no mp4 in this folder.

This is a pedagogical rebuild of the long-form explainer. Ten chapters form a
ladder: each one teaches one idea, opens with a question, and closes with a
takeaway. Landscapes are 3D surfaces on a camera that orbits inside a chapter.
A line of simulations extrudes into a surface, walls rise at the bounds, and
walkers move while the view turns. The learning-objective ladder is
[`LESSON.md`](LESSON.md). Cue-by-cue pictures and badges are
[`BEATS.md`](BEATS.md). Claims stay in [`RESEARCH.md`](RESEARCH.md). Round-0
notes are [`REVIEW.md`](REVIEW.md).

The next step is updating content and data with the newest run data. The
frames already drawn still use the October measurements the long-form film
used, plus the local slice in `sim/` (`grid.jsonl`, `line.jsonl`).

## Measured and schematic

Every picture carries a MEASURED, RULE, STANDARD, or SCHEMATIC badge.

**Measured:** the per-frequency ratio of run `w1-c0-N` and its loss +0.438;
the 2D slice whose vertices are simulations (`sim/grid.jsonl`); the straight
line between two real designs (`sim/line.jsonl`); family nudges; the r3diag
laser-scale cuts (13 designs, 117 simulations); method scores on the ledger;
the mid-band plateau +0.447 versus the case-6 basin −0.569; Round 2
(0.178576, rank 10/60) and Round 3 (0.179, rank 17/67).

**Schematic:** the opening noise-curve shapes, and the 3D terrains in chapters
7, 8, and 10, including every method path drawn on them. Those surfaces
illustrate basins and walks. They are not a reconstruction of the
~200-dimensional knob space, and they are not a learned latent space. The
measured slice in chapter 5 is two real directions through one design, with
every other knob held still.

## Frames

Contact sheet and round-1 style frames, not a finished film, are in
[`frames/`](frames/): `sheet-r0-ch1234.png` (chapters 1–4) and `r1a.png`–
`r1k.png`.

## This commit

This commit adds the lesson studio source and those frames. No experiments or
Codabench actions were performed for it. The scripts under `sim/` are retained
receipts the frames read. They were not run again here.
