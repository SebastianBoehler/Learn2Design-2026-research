# Lab round 2: hand-over frames, breadth and low-band races (November 30, 2026, ~01:00 UTC)

**Correction (2026-12-11).** The low-band screen measured differences in endpoint power routes. The Leonardo route-change count was within the later same-cluster rerun spread. Candidate ancestry at the race cut remains unobserved. [Cluster null revision](2026-11-30-lab-r7-refinement-plan.md#fix-lab-basins-uses-each-clusters-own-null-commit-369cd4b8)

**Question.** Round 1 found that racing at full fidelity from second zero (ffrace, ffres, ffknn) is ~0.14 deeper at
300 s but ~0.05 shallower at 900–1,200 s (`2026-11-29-lab-multicluster-r1-screens.md`). Can we keep the early depth
without the later loss, and can the race choose deeper power-route basins? The atlas says the deepest basin is reached
by ~16 % of runs and that 20–108 Hz carries the basin identity (`2026-11-29-landscape-atlas.md`).

**Setup.** Each idea is one 1,200 s screen: 12 topologies, seed 1, recorder off. Scores are paired against BASE on the
same cluster (Galvani: HX5 `screen-ref`; Leonardo: lab BASE b012+b014). They are given as d = method − BASE (negative
is deeper), with a bootstrap 95 % CI, at 300 s and 1,200 s. `lab basins` splits d at 1,200 s into same-basin polish and
valley change. The share criterion is the BASE-rerun null: 1/12 valley changes on Galvani. Methods are in `lab/r2/`,
tests in `lab/tests/test_r2_methods.py`, and the raw results in `fused2/data/lab/raw/<batch>/`.

## Results (round 2)

| node | idea | batch, cluster | d at 300 s | d at 1,200 s | valley changes (deeper / shallower) |
|---|---|---|---|---|---|
| i024 ffhand | 6-step ff audition cuts 1024 → 256, then BASE's low-fi race | b020 Galvani | +1.77 (raw audition values only) | +0.048 [+0.005, +0.103] | 5/13 (0 / 5) |
| i025 ffhead | as ffhand, plus ff descent of the best 64 until 0.3 of the phase | b021 Galvani | −0.050 [−0.102, +0.009], 8/10 | +0.038 [−0.000, +0.074] | 5/13 (1 / 4) |
| i027 wide | every start auditioned (4 ff steps), 512 into the race | b023 Leonardo | +0.84 | +0.029 [−0.015, +0.088] | 13/24 (5 / 8) |
| i028 lb6 | BASE, race grid 6 points at 20–108 Hz | b024 Leonardo | +0.112 [+0.056, +0.165] | +0.026 [−0.002, +0.062] | 10/24 (6 / 4) |
| i029 lb9 | BASE, race grid 5 low-band points + 4 above | b025 Galvani | +0.069 [+0.033, +0.109] | −0.000 [−0.024, +0.024] | 3/13 (1 / 2) |

Leonardo batches pair with two BASE batches, which gives 24 pairs. i026 niche (b022, Ferranti) is still running.

## What the screens show

- **The full-fidelity audition is a poor first cut.** Every frame that lets a 4–6-step full-fidelity audition pick the
  starts for the race moved runs into other valleys far more often than the BASE null, and mostly into shallower ones
  (ffhand 0 of 5 deeper, ffhead 1 of 5, wide 5 of 13). BASE's 50-step low-fidelity rung on all 1,024 starts selects
  better basins. Our reading: starts that end deep show it only after tens of steps. This agrees with the research
  guide's lesson that start selection decides depth, and refines it: the selection needs enough steps per start.
- **Early depth and breadth are separable.** ffhead's early descent recovers part of the 300-s gain (−0.050), but its
  race sees only 256 survivors. Round 3's ffhead2 keeps all 1,024 starts in the race.
- **The low-band race changes which valley the race picks, but at a cost.** The pure 20–108 Hz grid is the only round-2
  idea whose valley changes lean deeper (6 vs 4). It loses to within-basin polish (+0.027 [+0.005, +0.061]), which
  plausibly comes from the extra low-fi steps drifting the survivors toward the low band before the full-fidelity
  re-rank. The weighted grid leaves BASE's choice nearly unchanged.

## Queued next (rounds 3–4)

- i033 ffhead2 (b029): ff audition plus descent of 64 rows, then BASE's race over all 1,024 starts.
- i031 inpaintb (b027): 128 rows of BASE's cap replaced by donor mosaics (mismatched keys taken from matching donors).
- i032 nicheb (b028): lock-pattern clearing at BASE's own halvings.
- i034 lb6x (b030) and its control i035 b10x (b031): the low-band race, then full fidelity as soon as 128 survivors
  remain. b10x makes the same switch on BASE's grid.
