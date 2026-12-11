# ST1 protocol: is our −0.6 to −0.7 plateau the floor of our design family or a late-search failure? (November 28, 2026)

**Correction (2026-12-11).** The Round 4 fast rerun logged 23.75× as many evaluations. ST1 starts were frozen on November 28, and its continuation arms measure Adam under the tested caps. The test does not identify an optimizer-independent floor. [Claim ledger C4 and G8–G9](../publications/preprint-202612/claim-ledger.md)

Pre-registration, committed before any scored ST1 run. Owner approval: November 28, 2026, evening (campaign ST1,
relayed by the coordinating thread). Post-competition research; no Codabench action.

## Question and why it decides something

Our methods get deep early but stop: rep2-long reaches −0.56 at 30 min on Round 4, ahead of seament's −0.47, yet our
four-hour endpoints sit at −0.6 to −0.72. seament, with about the same official evaluation budget (~137k calls),
continues to −0.78 at 60 min and −0.92 at 120 min (`data/official-round4/checkpoints.csv`). Two explanations predict
different retargets for the HX4 harness:

- **(a) Family floor.** Our endpoints are at the floor of the design family we find. The 3.5 MW hard-side limit binds,
  and going deeper needs a different family (routing). HX4 should then be allowed to change the explore phase and
  structural moves (routing, which arms carry megawatts), not the late refinement.
- **(b) Late-phase failure.** The basin we are in goes deeper, and the late phase fails to follow it. HX4 should then
  be allowed to change the late phase (continuation, step sizes, restarts).

**Prior evidence.**
- *Power census:* 9 of 10 Round 4 fast-core endpoints sit at the hard limit, and the number of components above 1 MW
  tracks depth, r ≈ −0.70 (association, n = 10; [final-round gap §2](2026-10-30-final-round-gap.md)).
- *Pruning study:* constraint lifting on pruned components gains nothing; the hard limit holds our designs
  ([pruning study](2026-10-19-pruning-study.md)).
- *Local geometry:* exact reduced Hessians at four 4-hour N designs find ≤0.005 verified gain from polish or
  power-limit projection (Oct 7).
- *Power relaxation from generic starts* does nothing: Z2 homotopy at 4× the limits (Oct 25) and GC1 continuation
  (Oct 31). Both were tested from cold or generic starts, never from a deep endpoint with a long continuation.
- *Physics bound:* the loss is the mean over frequency of log10(sensitivity / reference). Where shot noise dominates,
  sensitivity scales as 1/√P, so doubling every power limit buys at most log10 √2 ≈ 0.15 at fixed structure, less
  where radiation pressure dominates. A relaxed gain well beyond 0.15 would mean the design reorganises rather than
  just using more power.

## Starts (no new topologies, no new optimisation before the arms)

For each of the ten Round 4 cases, the start is our deepest feasible 4-hour (14,400 s) endpoint in existing raw.
Eligible runs have official limits, the broadband objective, `success`/`ok` status and a stored bounded design.
`lab/st1/starts.py` picks them and writes `data/st1-20261128/starts.jsonl` with the source path and its SHA-256.
CPU re-evaluation on the reference simulator (`lab/st1/diagnose.py`, `diag-starts.jsonl`) reproduces every reported
loss to 1e-9, and all ten starts are feasible.

| case | start | source run | at 3.5 MW (≥0.99) | >1 MW | lock frac | legs >3 MW | series |
|---|---|---|---|---|---|---|---|
| c1 | −0.708 | CT1 global (Galvani) | 4 | 4 | 0.81 | 2 | 1 |
| c2 | −0.600 | HX1 steered-r14 4 h (Galvani) | 2 | 6 | 0.63 | 2 | 0 |
| c3 | −0.685 | HX1 steered-r14 4 h (Galvani) | 4 | 8 | 0.61 | 2 | 1 |
| c4 | −0.709 | HX1 steered-r14 4 h (Galvani) | 2 | 6 | 0.63 | 3 | 2 |
| c5 | −0.711 | r4fr3dff fast core (Ferranti) | 4 | 8 | 0.76 | 2 | 1 |
| c6 | −0.687 | CT1 global (Galvani) | 6 | 6 | 0.74 | 3 | 2 |
| c7 | −0.723 | H2H ctl (Leonardo) | 4 | 8 | 0.77 | 2 | 1 |
| c8 | −0.582 | CT1 thr05 (Galvani) | 4 | 10 | 0.78 | 2 | 1 |
| c9 | −0.635 | CT1 global (Galvani) | 0 (3.28 MW max) | 6 | 0.75 | 2 | 0 |
| c10 | −0.820 | r4fr3dff fast core (Ferranti) | 10 | 10 | 0.86 | 5 | 3 |

The mean start is −0.686. The r4fr3dff starts had about 22× the evaluations of an official run. They are kept
because the question is the depth of the basin, not budget matching.

## Arms

All arms run on Leonardo (`aifac_p02_1675` only), one A100 and 8 CPUs per run. A case's arms run on the same node
in the same wave.

The engine is `fused2/polish.py` through `polish_runner.py`, unchanged: the S2fT fused Adam kernel on the
differometor-fast core. Each run has one lineage per design plus four child slots running noise, reopen and clone
episodes of 256 steps from the current best (the small-perturbation restarts). A child replaces its parent when it is
better. Every logged value is an exact evaluation.

The power limits are scaled by `lab/st1/runner.py`, which scales dfbench's module-level thresholds before any trace
(fused_runner's `--power-margin` mechanism). Because the objective is sensitivity loss plus a squashed-ReLU penalty,
and `is_feasible` checks the same thresholds, scaling them moves the penalty and the feasibility test together.

| arm | what | horizon |
|---|---|---|
| **P** (polish) | official limits; stage 1 lr 0.02→0.0005, stages 2–3 continue the previous best at lr 0.005→0.0002 | 3 × 3,000 s (checkpoints at 50, 100, 150 min) |
| **R** (relaxed, all) | as P stages 1–2, with hard, soft and detector limits all ×2 | 2 × 3,000 s |
| **Rh** (relaxed, hard) | as R, but only the 3.5 MW hard-side limit ×2, which isolates the hard limit | 2 × 3,000 s |
| **R→P** | from R's 100-min design, limits re-imposed in stages ×1.6, ×1.3, ×1.1, ×1.0, each 720 s at lr 0.005→0.0002 | R's 100 min + 48 min = 148 min |
| **H** (hop) | 24 re-routing variants per start (`lab/st1/hop.py`): unlock one bright-leg mirror (90° tuning shift), resonate two dark mirrors at the ±360° bound, or both; polish screens them by merit and keeps the best 8 | 3,000 s |

The original start is not among H's variants. Optimizer seeds are the case's Round 4 seed, +1 for wave 2 and +2 for
wave 3. Smoke test first: c10 in debug QOS, with 300 s P, R and H runs and a 2 × 120 s R→P from a stand-in R result
(the start itself).
Smoke result (job 65441819, 11.5 min, 0.77 A100-h; not scored): all four run types finished. The ×2 record, the
logged starts (−0.81962, matching the CPU value) and the stage chaining were correct.

## Measurements

- **Per run:** `best` (official-limit feasible loss for P, R→P and H; feasible-at-×2 loss for R and Rh), `start_best`
  (the start re-evaluated in the job on the fast core) and the curve.
- **Paired change against the start:** mean, bootstrap 95 % CI (10,000 resamples over cases) and n, together with the
  number of cases deeper.
- **Paired contrasts at equal compute:**
  - R→P against P3, both at about 150 min of continuation.
  - H against P1, both at 50 min.
  - R and Rh against P2, both at 100 min. This one is in different units: it is the value of the extra power.
- **Diagnostics** with `lab/st1/diagnose.py` (CPU reference simulator, official limits) on every start and every final
  design:
  - loss and feasibility;
  - per-component hard-side power, count at the limit (≥0.99 × 3.5 MW) and count above 1 MW;
  - soft-side count at its limit;
  - tuning lock fraction (within 0.01° of k·180°);
  - legs above 3 MW and series pairs through a directional beamsplitter (PF0 tracer).
  - For R and Rh, also the per-component power reached under the relaxed limit (how many components use the headroom).
- **Readout:** `lab/st1/readout.py`, written before the main waves finish and committed with the result.

## How the data map onto (a) and (b) (no pass thresholds; effect sizes with CIs)

- **(b) is supported** in proportion to P's gain over 150 min. A clear gain that keeps growing from 50 to 150 min
  means the basin goes deeper and the late phase is the lever.
- **(a) is supported when:**
  - P gains little;
  - R or Rh gains clearly, with the headroom taken up by the components that sat at the limit;
  - R→P returns to about the start or P level.
  Rh against R separates the hard limit from the soft and detector limits.
- **A path through the infeasible region helps** if R→P ends deeper than P3 at equal compute. The late phase should
  then be allowed to relax the limit and re-impose it.
- **Nearby deeper families exist** if H ends deeper than P1 at equal compute. Structural re-routing moves then belong
  in the harness.
- **A relaxed gain near or below 0.15** fits power scaling at fixed structure. A much larger one means the extra
  power lets the design reorganise.

## Horizons and limits

- Every claim covers continuations of up to 150 min from 4-hour endpoints, not a fresh four-hour run.
- A small P gain does not rule out that a different late-phase method, run for a full four hours, would go deeper.
- H tests one class of single-step re-routing moves, not all families.
- Ten cases, one run per arm and case.
- The starts come from different methods and clusters. The arms are paired on the same start, so this does not bias
  the change against the start.

## Compute

Each case has three waves, chained with `afterany`. Wave 1 has 4 GPUs, wave 2 has 3 and wave 3 has 2. Waves 1–2 have
70-min wall limits. Wave 3 has 85 min, because the smoke showed each R→P stage pays about 4.5 min of start-up. That is 30 jobs, about 9 GPU-hours per case, so **about 90–105 A100-hours** including start-up. There is
no GPU cap (owner, Nov 28); A100-hours are logged in `data/st1-20261128/gpu_ledger.json`.

Galvani is not used. GS1-G holds its queue, and five of the ten Round 4 topologies hang there in warmup (CT1). Keeping
one cluster keeps the arms paired. Jobs are tracked by ID in `data/st1-20261128/jobs.json` and noted in
`fused2/leonardo/submitted.txt`. No other job is touched.
