# Handoff: design-space geometry and new search directions

**Correction (2026-12-11).** The 0.02 repeat spread describes the original replay sample. Later exact-449 repeats differed by as much as 0.208 on the dated panel. The repeat comparison combines optimizer seed and runtime variation. [Exact-449 repeat audit](overview-20261008-morning.md#exact-449-repeats-revise-the-noise-assumption)

October 7, 2026, 13:45 Berlin. Written for a fresh thread. Final deadline: October 15
AoE (last upload before it is scored on 10 private topologies). Submission N366 is
unchanged and remains the fallback.

Measured frequency gap (tip `402217f3`): typical N mid190 ≈ +0.45 vs case-6 ≈ −0.57,
gap ≈ 1.02. Package: [basin-gap-20261007](basin-gap-20261007/README.md).

Read in this order: this file → `docs/research/2026-10-06-strategic-review.md`
(full evidence trail of October 6–7) → `STATUS.md` top entries → the official
rules in `docs/submission.md` / `docs/scoring.md`.

## Where we stand

Round 3: our N scored +0.179 (rank 17/67). Top three: −0.540, −0.444, −0.238.
Reaching the top three needs roughly −0.25 or better, i.e. ~0.4 below N. N is the
public rank-4 ParallelAdam (donor transplants from Differometor-30k, 1024-point
screen, 16 Adam chains in sigmoid/logit coordinates); every submission since
September 10 has been a variant of it. The user's goal for the new thread: explore
genuinely new approaches, especially design-space geometry, instead of tuning N.

## Facts established October 6–7 (all with retained raw)

1. Throughput is not the gap: rank 2 has our exact call signature (batches of 8 at
   ~0.83 s/call). The winner logs 8 points per ~61 s from a custom loop. The gap
   appears in the first 15 minutes (winner −0.08, us +0.50).
2. Simulator cost: value ≈ gradient (~840 ms per batch of 8 on H100); full Hessian
   ≈ 90 s (≈350 gradients). differometor hard-codes complex128 dense solves.
3. N's designs are local optima: L-BFGS-B polish gains 0.001–0.005, Adam 0.000.
4. N's designs sit on the 3.5 MW hard cavity-power limit (97–99.8%) and use no
   squeezing; even with squeezing pinned at 10 dB the optimizer decouples every
   squeezer (angle oracle: zero angle sensitivity), because wrong-angle
   anti-squeezing is costly and at zero coupling the angle has no gradient.
5. Parameter geometry matters and N gets it by accident: donor tunings parked at
   ±360° (≡ resonance) are frozen by sigmoid saturation, which protects resonances.
   A constant-slope (triangle) tuning map with ~36° steps destroyed them (+3.7).
6. 4-hour, 8-case, same-A100 comparison: `loose` (unfrozen coordinates) +0.064 vs N
   (4/8 wins), `sqzloose` +0.052 (3/8). N's seed repeats agree within 0.02; the
   variants scatter up to 0.24 and lose N's donor basin on case 6 (−0.305 → +0.1).
7. A100 vs official H100, same seed: no systematic offset (median −0.016) but
   per-case basin differences (0.11–0.15, once 0.60 on case 9). Compare methods on
   the same hardware; A100 finals are not official per-case predictions.
8. Closed: donor-free random-start lanes (Codex layout lanes: 1.4–3.7 at 4 h);
   single-component structural moves after N (NLS: equal to a no-move control);
   exact-Hessian methods (too expensive); float32 (not available).

## Yardstick and existing baselines (no need to rerun N)

Retired Round 3 cases with published competitor scores (`lab/r3_replay/seeds.py`).
Same-A100 4-hour N baselines already exist (seed 0; seed 1 where given):

| Case | N A100 | Official N (H100) | Winner | Rank 2 |
|---:|---|---:|---:|---:|
| 1 | 0.297 / 0.283 | 0.332 | −0.618 | −0.485 |
| 2 | 0.413 | 0.273 | −0.544 | −0.447 |
| 3 | 0.375 / 0.354 | 0.343 | −0.596 | −0.510 |
| 4 | 0.185 | 0.334 | −0.616 | −0.484 |
| 5 | 0.402 / 0.412 | 0.410 | −0.313 | −0.325 |
| 6 | −0.305 | −0.315 | −0.514 | −0.449 |
| 7 | 0.274 | 0.164 | −0.557 | −0.460 |
| 9 | 0.407 / 0.394 | −0.198 | −0.568 | −0.404 |

Published 30/60-minute competitor values are conservative upper bounds
(`run_data/official_round3/1dc4d6e7d0ff/round3/participants/*/checkpoints.csv`).
A new method that is not below ~+0.2 at 60 min on these cases is unlikely to reach
the top three; that is a fair early stop for big-idea screens, not a family ban.

## Running at handoff

Restart portfolio (4 independent ~1 h N runs inside one 4 h budget, best kept),
cases 1/3/5/9, jobs 2946626–29, root `r3diag-w8-20261007`, finishing ~17:00–17:45.
Prediction: little or no gain, since N's seed variance is small. Nothing else of
ours runs; MTB, GADE and the Codex layout lanes are finished.

## How to run things (proven today)

Code: `lab/r3_replay/` (Round 3 replay, variants, diagnostics, planning, review),
`lab/nls/` (phase proxy, structural search, restart portfolio),
`lab/qn_portfolio/batched_lbfgsb.py` (K concurrent L-BFGS-B instances evaluated in
one batch; exact box constraints). Tests: `lab/tests/test_r3_replay.py`,
`test_nls*.py`, `test_batched_lbfgsb.py`. Full suite: 2303 passing.

- Render jobs: `.venv/bin/python -m lab.r3_replay.plan --out run_data/r3diag-20261006/stage --root <remote-root> --assets run_data/r3diag-20261006/stage/assets --wave <name> --time-limit 04:45:00 --job diag:<case0>:<variant[.sN]>:<seconds>`
  (kinds: `diag`, `polish`, `portfolio` with `N.4`, `nlsq`, `nlslane`). Case index
  is 0-based. Variants: `N`, `loose`, `triangle`, `sqz10`, `sqzloose`; `.s1` = seed repeat.
- Use a fresh remote root per code change (e.g. `/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-<wave>-<date>`):
  stage `lab/__init__.py`, `lab/campaigns/`, the code packages and `assets/` (copy
  from an existing root), verify sha256 local vs remote, then on the login node run
  `PYTHONPATH=<root>/repo setsid nohup <venv-python> -m lab.r3_replay.launch --spec ... --script ... --outcome ... &`
  per task (held submit, identity readback, release; 60 s polling). Venv:
  `/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python`.
- Retrieve: `rsync -a mlcloud-galvani:<root>/tasks/ run_data/r3diag-20261006/raw/<root-name>/tasks/`
  then `.venv/bin/python -m lab.r3_replay.review run_data/r3diag-20261006/raw`.
- Liveness without logs (arms only write at the end):
  `srun --jobid=<id> --overlap --ntasks=1 bash -c "nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader; ps -o etime,time,args -u gfh527 | grep lab."`
- A single `RESOURCE_EXHAUSTED ... 48.93GiB` line at arm start is N's normal
  screen-warmup fallback (batch 32 → 8) on the 40 GB A100s, not a failure.

## Open task 0: clean final package (do first, low effort, high risk reduction)

The organizers repaired our package by hand in Round 2 and Round 3 (email:
`run_data/official_round3/1dc4d6e7d0ff/organizer-email-screenshot.jpg`). Round 3
fixes: our `exec(compile(...))` source loader → regular module; `problem._optimization_pairs`
references → `obj.optimization_pairs`; removal of the per-donor `UIFOProblem`
fallback (`rank4_compatible.py` lines 163–164). They asked for a direct, regular
module using only the documented Objective. Build one `submission.py` whose class
directly subclasses `dfbench.OptimizationAlgorithm`, bundle the assets, run the
upstream `tools/validate_submission.py`, and confirm behavior equivalence on one
short GPU run. Uploading still needs the user's explicit approval.

## Main direction: geometry of the design space

The data says the binding problem is the metric: each parameter type lives on its
own manifold with its own natural scale, and the feasible set is a curved surface.

- Tunings: circles (mirrors 180°, beamsplitters 180°/cos α); near resonance the
  meaningful step is the cavity linewidth (~1e-3–1e-1°), far from it tens of degrees.
- Reflectivities: log-transmission scale (finesse ∝ 1/T); logit is natural.
- Mass, length, power: multiplicative scales.
- Feasibility: our optima sit on the hard-power boundary.

Legal constraint: the Objective exposes only scalar loss, gradient and aux, so the
Fisher/Gauss-Newton metric of the 50-point sensitivity curve is not available in a
submission (`import differometor` is forbidden). Legal curvature: Hessian-vector
products of `obj.value_function()` / `value_function_aux()` inside our own JAX loop
(after `start_logging()`, logged via `log_evaluation`), ≈2–4 gradients each.

First experiments (each 4 h on cases 1/3/5/9, compared with the N baselines above):

1. Curvature-scaled local search: truncated Newton-CG / trust region with HVPs,
   batched over 8 chains (vmap of jvp-of-grad), starting from N's screened starts.
   Measure: does it move designs that L-BFGS and Adam cannot (fact 3)?
2. Linewidth-aware tuning coordinates: estimate each tuning's local curvature
   d²L/dθ² (one HVP with a unit vector, or finite differences) and set its step
   radius from it, so resonances are kept without relying on saturation.
3. Constraint geometry: move along the hard-power boundary instead of bouncing off
   it. Optical powers scale linearly with laser power, so any design can be projected
   onto the boundary by rescaling lasers (max hard ratio = 1 − ε); combine with a
   tangent-space step or a log-barrier instead of the squashed penalty.

## Further new ideas (ranked by evidence)

4. Squeezer coupling with an inner-optimized angle: evaluate each candidate at its
   best squeeze angle (small angle batch), so coupling can never hurt and routing
   gets a gradient. Fact 4 says this is the missing mechanism for squeezing.
5. Resonance locking phase: maximize stored power (aux `power_values`, hard group)
   with tuning scans before sensitivity optimization, as real detectors acquire lock.
6. Better donors through symmetry: donors are Hamming distance 7–11 of 21 characters;
   canonicalize topologies under the grid's D4 symmetry before matching.
7. Design-space world model (after October 15): latent manifold of the corpus
   designs with a learned flow toward better designs, mainly as an analysis of which
   structures distinguish good designs; candidate for the joint publication.

## Process rules that worked

- Judge new families against published competitor per-case values and the same-A100
  N baselines; screen big ideas at 60 min, confirm at 4 h with ≥2 seeds per case.
- Give a new family several short iterations before judging it; record a control
  (e.g. a no-move child) so mechanism and plain continuation can be separated.
- Never overwrite code under a root whose jobs are running; new root per change.
- Gates must test what they mean: the portfolio gate wrongly required each segment
  to set a new global best (fixed in `segment_best`).
- zsh: write `${c}:N`, not `$c:N` (zsh modifiers).
- Uncommitted at handoff: all of `lab/r3_replay/`, `lab/nls/`, `lab/qn_portfolio/`,
  their tests, the two research docs, STATUS/guide edits; Codex has concurrent
  uncommitted edits (concept lab, technical report). Commit only with approval.
