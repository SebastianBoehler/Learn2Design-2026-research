# F2 protocol: donor transfer in a synthetic market with a planted optimum (October 20, 2026)

Predeclared before any donor, shuffled or restart run. Code: `lab/transfer/f2_market/`
([README](../../lab/transfer/f2_market/README.md)); plan context: F2 in
[2026-10-19-transfer-testbeds.md](2026-10-19-transfer-testbeds.md). Only cold-start runs on the calibration
instances (seeds 900–903) were looked at before this document was frozen; see "Calibration record".

## Question

Does "archive of solved instances → donor transfer → screened successive-halving audition → parallel Adam"
reach the in-class optimum of a new market faster and more often than the same compute spent without
donors? This validates the method where truth is known. It says nothing about edge in real markets.

## Testbed (frozen in `market.py`, `FAMILY`)

- Market: 6 observed exogenous signals (white noise), 4 assets. Each asset's expected next return is a sparse
  sum of signals filtered by Gaussian lag bumps with hidden delays (0–47 steps) and widths; information
  coefficient 0.06–0.12 per active pair. A hidden two-state volatility regime scales noise (×1.5–2.5) and
  alpha. Proportional and quadratic costs. Train horizon 2048, 3072 or 4096 steps, 8 paths.
- Family structure: an archetype (family seed 2026102001) fixes which pairs are active, their delays, widths
  and signs; each instance jitters delays (σ = 1.5 lags), flips 10 % of active flags and 10 % of signs, and
  redraws regime, costs, volatilities and horizon. Donors can therefore help only through delays and the
  joint structure, which the shuffled control destroys.
- Strategy: 84 parameters (per pair: weight, bump centre, bump width; per asset: bias, FIR smoothing,
  volatility-scaling exponent). Soft positions (tanh), smooth costs. Objective: −(mean pnl − 0.05 var pnl).
- Multimodality: a bump centred away from the true delay sees a white signal and gets almost no gradient,
  so every active pair is a basin-finding problem; the true kernel family equals the strategy's.

## Fidelity gates (all must pass before the main runs are read)

1. Determinism: simulation and objective are bit-identical for the same seeds (test).
2. Finite gradients at random and planted starts (test); runs report a non-finite count, expected 0.
3. No look-ahead: positions at t use signals ≤ t and earn r(t+1); planted delays shifted by 12 lags lose
   the edge (test); a null market (IC = 0) has no out-of-sample edge while in-sample fits look positive (test).
4. Reference = in-class optimum: planted parameters refined on an independent population set (64 × 2048
   steps) from the planted start and 3 perturbations. Gate: in ≥ 95 % of archive instances no factory run
   exceeds out-of-sample skill 1.02. A failure means the reference search is inadequate; fix it before reading.
5. Train / test / population are independent path sets. Runs see only train; selection of the final chain
   uses train loss only; all metrics use the test set (32 × 2048 steps).

## Design

- Archive: instances 0–63, solved cold (`factory.py`, budget E, 16 chains, seed 20261020). The donor arm
  uses every archive row (64 candidates). Evaluation instances 1000–1031 (none in the archive), optimizer
  seeds 1–3, all four arms: 384 runs.
- Arms, all at exactly E evaluations (one evaluation = one train-objective value or value+gradient for one
  parameter vector), 16 parallel chains, same Adam (lr 0.05, cosine to 0.005 over the budget):
  - **cold**: 16 random starts, Adam for the whole budget.
  - **restarts**: 64 random starts → screen (1 evaluation each) → best 64 get 25 steps → best 32 get 50 steps
    → best 16 continue. Same machinery and the same N as the donor arm: this is the best-of-N correction.
  - **donor**: the same with the 64 archive solutions as candidates.
  - **shuffled**: the same with each donor's values permuted among its coordinates of the same property
    (weights, centres, widths, biases, smoothing, exponents). Marginals kept, structure destroyed.
- Budget: E = 40,000. Calibration showed cold chains plateau after about 10,000 evaluations, so a larger
  budget would not change the cold arm; the audition arms use 3,264 evaluations to audition and the rest
  to refine.
- Secondary (run after the primary, read separately): the same design with delay jitter σ = 8 lags
  (archive 0–63, evaluation 1000–1015, seeds 1–3). Prediction: the donor gain shrinks toward the shuffled
  control. A dose response is more convincing than one family.

## Metrics (all out of sample)

- Skill = J_test(selected chain) / J_test(reference); lock = skill ≥ 0.85 at the end of the budget. 0.85 sits
  below the ceiling (the in-sample optimum next to the reference, refined on train: skill 0.92–0.95 in
  calibration), so a lock is reachable by optimisation from the right basin despite overfitting.
- Primary 1: lock rate. Primary 2: evaluations to lock (first checkpoint, every 1000 evaluations, with skill
  ≥ 0.85), summarised as restricted mean censored at E (RMST).
- Structural (exact, possible only because the truth is planted): delay recovery = fraction of active pairs
  whose bump centre lies within 2 lags of the planted delay with the planted sign. Reported per arm and in
  every contrast; it separates basin finding from overfitting. Wall-clock to lock is reported but not used for
  the decision (shared CPUs, unequal hardware).
- Secondary: median final skill; in-sample minus out-of-sample gap per arm (overfitting); archive skill;
  ceiling skill per instance.
- Unit of analysis: the instance. Per instance, average over the 3 seeds; paired differences between arms;
  95 % bootstrap CI over instances (10,000 resamples, `summarise.py`).

## Decision rule

Transfer is supported only if all hold:

1. donor − cold lock rate ≥ +0.15 with CI excluding 0, and donor RMST below cold with CI excluding 0
   (if cold never locks, RMST is E for cold and the RMST criterion reduces to the lock criterion);
2. donor − restarts lock rate > 0 with CI excluding 0 (otherwise: "audition / best-of-N helps", not transfer);
3. shuffled − cold lock rate < half the donor gain, and donor − shuffled CI excludes 0 (otherwise: "generic
   marginals help", not structural transfer).

If gains appear only in wall-clock (evaluations per second), report "fast simulator helps", not transfer.
A null on 1 with lock rates near 0 or 1 in every arm is uninformative (budget or threshold mis-set), not a
rejection; then read delay recovery and skill contrasts, flagged as secondary.

## Calibration record

Cold start only, 16 chains, budget 40,000, instances 900–901 (neither archive nor evaluation instances), on a
shared laptop CPU. Raw lines in the hand-over note; nothing else was run before this document was frozen.

1. First family (IC 0.04–0.08, 4 train paths of 512–2048 steps), instance 900: cold reached in-sample loss
   −0.103 against the reference's −0.051 on train, and out-of-sample skill −2.04. The in-sample optimum was
   noise: the largest spurious correlation over 24 slots × 48 lags (about 3.75/√8192 ≈ 0.04) matched the
   true IC. Changed to IC 0.06–0.12 and 8 train paths of 2048–4096 steps (the values above).
2. Frozen family: reference starts agree to 3e-4 (one basin around the planted parameters); the refined
   reference beats the raw planted parameters on the population set (−0.128 vs −0.108 on 900). Ceiling
   skill 0.953 (900), 0.924 (901). Cold: skill 0.621 and 0.652 on 900, flat from 10,000 evaluations on
   (stuck in partial basins). Instance 901 cold runs were stopped unfinished (shared CPU at load ~300).
3. Consequences frozen here: lock threshold 0.85 (was 0.95, unreachable below the ceiling), delay recovery
   added, budget rule replaced by a fixed E = 40,000.
