# LESSON — Learn2Design, explained from zero (16:9)

> **Oct 14 update:** chapters 1–9 below are current. The old chapter 10 (recap) was replaced by chapters 10–13 (library, first hour, designs that travel, where we stand); their cues live in `studio/narration.py` and their sources in the README table.

Gate 1 of the lesson rebuild. This file is the learning-objective ladder: the beats, the narration and every
visual must serve one of the ten objectives below. The claim IDs (C##) point to `RESEARCH.md` (copied unchanged
from the longform film); the new local measurements are `SIM-GRID` and `SIM-LINE` (see `RESEARCH.md` §10).

## Why we are rebuilding

Sebastian's feedback on the longform film: it looks fine, but he can't tell what each section is trying to teach.
He wants the film to be pedagogically simple, with each concept building on the last. It should start from the
fundamentals so a newcomer understands what the problem is, what we are doing and how it all reduces to
something you can see. It should be in 3D, with landscapes that rotate and animate so you see them from several angles.

The old film was a research report: dense, numbers first, seven chapters that each carried several ideas.
The lesson inverts that. It teaches one idea per chapter, in plain words, and only uses numbers that serve that idea.

## Who it is for

A smart newcomer: no physics, no optimization background. By the end they should be able to explain to a
friend what Learn2Design asks, what a loss landscape is, why it is hard, what we tried, and where we stand.

## Rules for every chapter

1. **One idea.** Each chapter teaches exactly one objective. It is shown on screen as a one-sentence takeaway.
2. **Builds only on earlier chapters.** No term is used before it is defined. Each new term is defined in plain words the first
   time it appears (on screen as a small "TERM: definition" tag).
3. **Shape: question → show → takeaway.** Each chapter opens with a spoken and on-screen question, shows the idea
   (mostly with one persistent visual that evolves rather than a sequence of unrelated slides), and closes with the takeaway, which is spoken and shown.
4. **Recap at each transition.** A short ladder card stacks the takeaways so far as steps, with the newest one lit.
5. **Honesty.** Every visual carries a MEASURED / RULE / STANDARD / SCHEMATIC badge. No invented numbers. The landscape is
   a slice of the ~200-D knob space, never a "learned latent space". Method paths drawn on a surface are SCHEMATIC;
   method scores are MEASURED.
6. **3D where it teaches.** The landscapes are real 3D surfaces (perspective, shading, contour lines) on a slowly orbiting
   camera. They morph rather than cut: a line extrudes into a surface, walls rise, walkers move while the camera orbits.

## The ladder

| # | Chapter | Opening question | Objective, which is the on-screen takeaway | Depends on | Main visual | Evidence |
|---|---|---|---|---|---|---|
| 1 | A ripple in space | What are we trying to hear? | **A detector has one job: notice a tiny change in length.** | (none) | a grid of space breathing as a wave passes; a ring turns into an ellipse | STANDARD physics, SCHEMATIC drawing |
| 2 | A circuit of light | How do you measure a change that small? | **A design is one setting for each of about 200 knobs.** | 1 | an L-shaped interferometer drawn as light paths; beams cancel, and then a flicker appears; knobs appear on parts; the 3×3 hidden grid; "~200 knobs · 4 h · 10 layouts" | RULE C01–C05 C07, SCHEMATIC |
| 3 | What "better" means | How do we tell a good design from a bad one? | **Better means a lower noise curve than the reference, Voyager.** | 2 | noise vs frequency; a curve sinks below the dashed Voyager line | SCHEMATIC shapes, RULE C11 C12 |
| 4 | One number | How do you rank two curves? | **Each design gets one score, the loss. Lower is better.** | 3 | 50 sample points; divide and take the log; average; the real run collapses to +0.438 | RULE C10 C12 C14, MEASURED C16 C17 |
| 5 | A landscape of scores | What happens to the score as we turn the knobs? | **All knob settings with their scores form a landscape. We can only look at it in 2-D slices.** | 4 | 3D: one knob gives a measured line, which **extrudes** into a measured 2-D surface (each vertex is one simulation); the camera orbits; a star of 184 axes shows that the slice is 2 of them; "not a learned latent space" | MEASURED SIM-GRID, RULE C23 |
| 6 | Walls | Can a knob go anywhere? | **Limits are walls, and the best designs press against them.** | 5 | 3D: **walls rise** at the bounds on the measured surface (the tuning bound at 360°, and the power limit where the penalty switches on); 13 measured laser cuts as 3D ribbons all break at ×1.1 | RULE C13 C15 C30, MEASURED SIM-GRID C38 C40 C41 |
| 7 | Walking downhill | How do you find low ground without seeing the map? | **Optimizing means walking downhill. Where you start decides which basin you reach.** | 5, 6 | 3D schematic terrain (labelled SCHEMATIC) with a plateau, a shallow basin and a deep basin behind a ridge; a walker follows the slope; two starts end in two basins; measured cliffs/flats (SIM-FAM); measured straight line between two real designs climbs over a ridge (SIM-LINE) | STANDARD, SCHEMATIC terrain, MEASURED SIM-FAM SIM-LINE |
| 8 | The methods we tried | Which ways of walking did we test? | **Every method we tried improved locally. None reached a deeper basin.** | 7 | the **same** 3D schematic surface; each method is a different walker (scatter, single path, 16 chains from donors, micro-steps, scattered shakes); camera orbits; measured ledger | SCHEMATIC paths, MEASURED C50–C67 |
| 9 | What the data says | So where do we stand? | **We sit on a plateau. The leaders reach a deeper basin, and they get there early.** | 4, 7, 8 | 3D measured waterfall of 12 per-frequency curves (11 plateau designs and case 6) orbiting; gap bracket; laser-cut check 13 designs / 117 sims; official R2 and R3 cards; race at 15 min | MEASURED C41 C53 C80–C84 |
| 10 | Recap and what's next | What did we learn, and what do we do now? | **Next: get into the deep basin first, by starting smarter.** | 1–9 | the ladder climbs step by step; the schematic surface is shown one last time, with a wider ring of starts; deadline 15 Oct AoE | MEASURED C69, RULE C09 |

## Terms, in order of first use

| term | defined in | plain-words definition (on screen) |
|---|---|---|
| gravitational wave | 1 | a ripple of space itself, from colliding black holes or neutron stars |
| interferometer | 2 | two beams of light that cancel unless an arm changes length |
| knob | 2 | one adjustable setting: a reflectivity, a position, a laser power, … |
| layout / topology | 2 | which parts sit where on the 3×3 grid (fixed and hidden in the challenge) |
| noise | 3 | random jitter that can hide a real wave |
| frequency | 3 | the pitch of a wave, in hertz (flips per second) |
| Voyager | 3 | a strong reference design by human experts; the yardstick |
| log10 | 4 | counts factors of ten: +1 = ten times noisier, −1 = ten times quieter |
| loss | 4 | the one score; lower is better |
| simulation | 5 | one run of the physics model: one design in, one loss out |
| landscape | 5 | every knob setting with its loss as height |
| slice | 5 | two directions through one design, all other knobs held still |
| bound / wall | 6 | the allowed range of a knob, or a power limit you may not cross |
| gradient | 7 | the slope under your feet: which way is downhill, and how steep |
| basin / local minimum | 7 | low ground where every direction leads uphill |
| plateau | 7 | wide, nearly flat ground: there is little slope to follow |
| donor | 8 | a good design borrowed from a library of ~30,000, used as a starting point |

## What a viewer should be able to say at the end (assessment)

1. "The detector measures tiny length changes with light; its ~200 knobs shape a noise curve."
2. "The curve becomes one score; lower is better; zero is the Voyager reference."
3. "Every knob setting has a score, so together they form a landscape; we can only look at 2-D slices of it."
4. "Limits are walls, and good designs lean on them."
5. "Optimizers walk downhill; where they start decides the basin."
6. "Everything we tried polishes the basin we are in; the leaders find deeper basins early."
7. "So the next lever is the start."

## Not in the lesson (deliberately)

The Hessian spectrum, sigmoid saturation |z|≈27.6, linewidths, and the per-method gain tables are left out. They are true and
sourced (RESEARCH.md), but they would each need their own chapter, which would break the one-idea rule. The ledger in chapter 8 keeps the
measured scores only.
