# Does the depth half transfer? Commit and annealing copy on F2 and O4 (predeclared 2026-10-22)

Written before any depth run. The transfer testbeds so far test only the **breadth** half of the method: archive →
donor starts → audition → parallel Adam. The UIFO method adds two **depth** stages:
- **commit:** at 33 % of the budget, the two best chains continue alone with fresh Adam moments;
- **leader + annealing copy:** at 75 %, the better chain continues beside a copy of itself whose step size decays.

This campaign asks whether those stages also help outside interferometers, with and without donor starts. Without
it, the claim stops at "donor starts transfer"; with it, the full breadth-to-depth method is tested.

## Implementation
- `--depth` replaces only the final parallel-Adam phase. Starts, audition, budget and random stream are unchanged, so
  a depth run and its plain twin (same arm, instance, seed) are identical until the commit. This is checked by tests
  in `lab/tests/test_f2_market.py` and `lab/tests/test_o4_esqueranto.py`.
- Code: `lab/transfer/f2_market/optim.py:refine_depth` and `lab/transfer/o4_esqueranto/arms.py:refine_depth`.
- Settings follow the submitted method: commit at 0.33 to two chains with fresh moments; solo at 0.75; the copy's
  step size falls linearly to 0.1 × the main schedule's final step size.
  - **F2:** the main schedule is the cosine decay to 0.1 × lr0; the leader stays on it.
  - **O4:** constant lr 0.03; the copy falls to 0.003.
- **Deviation from UIFO:** the commit is unconditional at 0.33, because the testbeds have no feasibility constraint
  and no "negative loss" criterion.

## Grid (paired with the existing plain runs; same instances, seeds, budgets)
- **F2:** 32 test instances × arms {cold, restarts, donor} × seeds 1–3 with `--depth`, budget 40,000 = 288 runs.
  Plain twins: `lab/transfer/f2_market/data/primary/runs/`.
- **O4:** 24 test instances × arms {cold, restarts, library} × seeds 0–4 with `--depth`, budget 24,000 = 360 runs.
  Plain twins: the stage-C campaign (`campaign/runs`).
- Shuffled arms are not repeated; they already separate structure from value statistics.

## What is measured and reported (effect sizes with uncertainty; no pass/fail cutoffs)
- **Primary.** Per arm, the paired difference depth − plain in final best loss:
  - F2: train loss, plus test skill reported alongside;
  - O4: log10 of the final loss (loss = 1 − F + penalties spans 1e-15 to 1, so differences are read on a log scale);
  - reported as the mean and median over (instance, seed) pairs, with a 95 % bootstrap CI over instances and
    wins/losses (sign test).
- **Secondary.**
  - Lock rate and evaluations to lock per arm with and without depth.
  - Out-of-sample gap (F2), so a depth gain from overfitting the training paths is visible.
  - Leader vs annealing copy at the end, the within-run comparison as in UIFO.
- **Contrasts that answer the question.**
  1. **Full method vs breadth only:** donor/library + depth vs donor/library.
  2. **Depth without breadth:** cold + depth vs cold.
  3. **Whether depth helps more after good starts:** the difference between 1 and 2, per instance.
- **Readings.** These are stated before the data as ranges, not gates:
  - a depth effect whose CI excludes 0 in the donor arm supports "the full method transfers" on that family;
  - a CI spanning 0 means the depth stages add nothing measurable there;
  - a negative effect for cold but not for donors would say depth needs good starts.
  - Both families are reported, whichever way they go.

## Compute
CPU JAX on Galvani v100/2080 nodes (partition QoS gpunormal, the GPU idle), one GPU slot per job like the earlier
F2/O3 campaigns.
- **F2:** 32 jobs (one per instance, 9 runs; ≈ 11 min median per run → ≈ 2 h).
- **O4:** 48 jobs (the stage-C shards with 3 arms: 9 or 6 runs each, ≤ 2.5 h).
- Nothing runs on the local machine.
