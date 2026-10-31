# Leonardo qualification Q1–Q4 (October 31, 2026)

**Question.** Can campaigns move from Galvani to Leonardo (EuroHPC project `aifac_p02_1675`) without changing what our
results mean? Three things decide it:
- Leonardo must compute the same objective.
- It must run our optimizers at a known speed.
- It must not reproduce the warmup hang seen on Galvani.

The human authorized this on Oct 31: "set up Leonardo and do the first test runs there".

**Setup.** The work area is `/leonardo_work/AIFAC_P02_1675/l2d`.
- The packages and `fused2` code are copied from Galvani, and all 209 files are hash-equal.
- The one deliberate difference is the JAX CUDA 12 build (0.9.0.1), because Leonardo's driver is 535. Galvani uses
  the CUDA 13 build.
- Every run reports the same package hash as Galvani (`7468924537…`).
- Scripts: `fused2/leonardo/`.
- Raw data: `fused2/data/leonardo-q-20261031/`, which holds `raw/` (a mirror of `$L/runs`), `SHA256SUMS` (equal to
  the Leonardo-side hashes), `sacct.txt` and `q23-readout.txt`.

All four jobs completed with exit code 0 and were charged to `aifac_p02_1675`, about 6.6 GPU-h in total. The
project balance still showed 0 used at 21:55 UTC.

## Q2/Q3: the same objective; trajectories drift apart, outcomes agree

We reran INIT1 stage A unchanged on Round 4 c1 and Round 3 c2: 1184 library transplants, 300 Adam steps, and the best
64 continued to 1500 steps. We compared each start's merit curve with Galvani's stored sweep.

- **Step 0 agrees to rounding.** On all 1184 starts the largest difference in starting merit is 2e-9. Q1's gap of up
  to 0.15 therefore came from how Q1 rebuilt the starts, not from the platform.
- **Trajectories then drift apart.** After 20 steps the median start differs by 3e-6, but the worst by 1.7. After 300
  steps the median difference is 0.06–0.08, and one start flips between feasible and infeasible. The two GPU builds
  round differently, and the optimizer amplifies those differences. On Round 3 c2 the set of starts that S2fT admits
  after its 20-step trial is no longer identical.
- **Outcomes agree to within a few hundredths.** On Round 4 c1, Galvani reached −0.292 at 1500 steps and Leonardo
  −0.273 (8th best −0.190 vs −0.174). On Round 3 c2, Galvani reached −0.593 and Leonardo −0.603 (8th best −0.514
  vs −0.511).
- **Speed.**
  - Optimization runs 8–10 % slower than on Galvani: the sweep phase takes 1.08–1.09× as long.
  - Compiling is 18–20 % faster with 8 CPUs.

## Q4: four runs per node work, and the hang does not reproduce

Four instrumented one-hour S2fTX runs ran side by side on one node, on Round 4 c1, c2, c4 and c7 with the official
seeds.

- **Round 4 c2 now runs normally.** On Galvani, with 2 CPUs, it never left the first fused-kernel call (D0). Here,
  with 8 CPUs, warmup finished, the kernel compiled in 85 s and the run reached −0.428. The D0 hang was therefore most
  likely a CPU-starved compile, not a defect in the kernel.
- **Sharing a node costs little.** Round 4 c4, run with the same seeds as Galvani's D0, did 161 evaluations per
  second alongside three other runs, against 167 alone on Galvani. It reached −0.638 against Galvani's −0.613. The
  difference is within the drift Q2/Q3 shows.
- **Other results:** c1 −0.441, c7 −0.629. All four runs ended within their budget.

## What it means

- **The objective is the same on both clusters,** and a single run's outcome changes by about as much as a different
  floating-point build changes it.
- **Runs are not bit-reproducible across clusters.** Paired comparisons should keep both arms on one cluster. A
  method comparison should not mix Galvani controls with Leonardo treatments until Q5 shows that the run-level
  distributions agree.
- **Packing four runs per node with 8 CPUs each is the right layout.** It also removes the reason the six silent
  INIT1 topologies failed.
- **Next step, which needs its own approval: Q5.** Replicate ten Round 3 four-hour S2fTX runs × 2 seeds that have
  Galvani counterparts, about 80 GPU-h. Report the paired difference with a CI. If it agrees, Leonardo takes over the
  next wave.
