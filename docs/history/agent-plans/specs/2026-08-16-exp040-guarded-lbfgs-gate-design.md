# EXP-040 Guarded L-BFGS Gate Design

Date: 2026-08-16
Status: approved design, not yet launched

## Objective

Test whether late, local quasi-Newton refinement improves the incumbent clipped
Adam trajectory without repeating EXP-019's evidence-loss and infeasibility
failure. The experiment is a rejection gate, not a submission decision.

## Evidence boundary

- Raw per-arm JSON is authoritative and must be written atomically before any
  optional W&B export.
- Dfbench's deterministic `warmup_value_and_grad()` runs before the clock as
  required by its API and permitted by the official JIT-warmup rule. It cannot
  select or adapt a candidate.
- Random-base generation, initialization, evaluation, selection, and all other
  target-dependent adaptation occur after `objective.start_logging()`.
- Never rerun a successful arm or change this protocol after the first paid arm.
- Never touch latenttrace, upload to Codabench, or alter submission 42.
- Preserve a hard RunPod balance floor of `$4.00` before every paid promotion.

## EXP-040 protocol

Run a fresh paired gate on public topology seeds 86--88. For each seed, run the
control first and the candidate second. Each arm receives 300 scored seconds.

### Shared path

- Generate one random unbounded base after the scored clock starts.
- Freeze and record its hash so the paired arms can prove identical bases.
- Optimize with global-norm-clipped Adam at learning rate `0.2`.
- Record best finite-feasible loss, feasibility fraction, evaluation count,
  scored duration, checkpoint curve, intervention time, throughput, hardware,
  runtime versions, source fingerprint, and W&B status.

### Control

Run clipped Adam for the entire 300-second clock.

### Candidate

1. Run the identical clipped-Adam path through 85% of the scored clock.
2. Retain the best finite-feasible Adam incumbent and its parameters.
3. Initialize Optax's memory-10 L-BFGS inverse-Hessian direction at that
   incumbent, followed by global-norm clipping at 1.0 and a fixed 0.2 step.
4. Spend the final 15% of the clock on this fixed-step local refinement; do not
   use the zoom line search whose compilation exceeds the short tail.
5. Keep every earlier feasible evaluation in the same Objective history, so an
   infeasible L-BFGS tail cannot erase the retained incumbent.
6. Log each main L-BFGS-direction iterate through the public Objective
   interface.

## Frozen EXP-040 gate

Pass only if every condition holds:

1. candidate wins at least two of three paired seeds;
2. candidate paired arithmetic mean best-feasible loss is lower;
3. every arm reaches at least 98% of its 300-second scored duration;
4. every arm retains a finite feasible result;
5. paired random-base hashes match for every completed seed;
6. the candidate switches at 85% and executes a non-empty L-BFGS tail;
7. L-BFGS produces a new feasible best after the switch on at least two seeds;
8. all target processing is inside the scored clock;
9. all arms report the frozen source fingerprint and runtime identity.

If the candidate loses the first two completed pairs, stop before seed 88
because the two-of-three win gate is mathematically unreachable. Any invariant,
duration, fingerprint, or paired-base failure invalidates rather than rejects the
gate.

## Promotion sequence

EXP-040 success authorizes only a separately preregistered EXP-041 confirmation:

- seeds 89--91;
- 1,200 scored seconds per arm;
- identical 85% Adam / 15% L-BFGS split and paired order;
- the same robust and mechanistic pass conditions.

EXP-041 success authorizes only a separately preregistered EXP-042 long test:

- seeds 92--94;
- 3,600 scored seconds per arm;
- identical mechanism and paired order;
- the same robust and mechanistic pass conditions;
- launch only after a live balance and projected-cost check confirms the `$4`
  floor. A top-up will be required at the current balance.

Any failed gate closes this fixed guarded-L-BFGS branch. It does not authorize
switch-fraction tuning on the same seeds.

## Cost envelope

- EXP-040: 30 scored GPU-minutes, approximately `$0.80`; reserve up to `$1.50`
  for startup, validation, and synchronization.
- EXP-041: 2 scored GPU-hours, approximately `$3.18`; reserve up to `$4.00`.
- EXP-042: 6 scored GPU-hours, approximately `$9.54`; reserve up to `$11.00`.

Live RunPod balance and total spend rate must be checked before each launch.

## Concurrent offline work

While EXP-040 runs, analyze existing artifacts without modifying its frozen
source or gate:

1. quantify late Adam improvement and checkpoint-rank reversals at 75% and 85%;
2. audit the historical Adam learning-rate evidence (`0.03`, `0.05`, `0.1`,
   and `0.2`) for mechanism interactions. EXP-040 remains a clean `lr=0.2`
   causal gate. If it passes, the audit decides whether EXP-041 preserves
   `0.2` or first requires a separately preregistered development-only
   interaction screen on reused seeds; fresh promotion seeds remain untouched;
3. rank the remaining research candidates against prior evidence, clock
   compliance, implementation risk, and expected gain:
   curvature-triggered polish, Hessian or negative-curvature rescue,
   direction-only reset, saturation-aware local charts, online feasibility
   tangents, annealed reheat, long reset confirmation, and learned or surrogate
   methods;
4. diagnose and repair the optional W&B export `KeyError`, then test it without
   exposing credentials;
5. prepare any EXP-041 package only as a draft until EXP-040 passes.

Offline analysis may recommend a different future branch, but it cannot change
EXP-040 after launch or bypass its stop rule.

## Verification before launch

- focused unit tests for paired-base equality, the 85% switch, incumbent
  retention, infeasible-tail recording, early-stop logic, and gate evaluation;
- static compilation of all EXP-040 Python sources;
- short local smoke proving atomic JSON is written before optional W&B export;
- A100 preflight proving the L-BFGS path compiles, switches, and records a finite
  feasible incumbent;
- frozen source fingerprint and preregistration snapshot written before the
  first paid gate arm.
